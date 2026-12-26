"""Case files: the simulated investigations.

Which case a caller may open is decided in one place: resolve(case_id, me) -> {key, case, kind, task, xp, secret}.
    c1..c8 the cabinet · b1..b3 bias traps · s2612.. the season (from its month) · f1..f3 French
    x....  a case written by an instructor: its author alone may open it like this (a preview)
    <any of these>@<TASK>  set as class work: only a member of that class (Classroom.member_task), kept apart, no XP
A run (table case_runs) remembers what the agent found, pinned, answered, which hints they took and how
many wrong answers they gave. Score = 100 - 8 per hint - 4 per wrong answer - the price of a gate decision
- 15 for a wrong conclusion in a bias trap (never below 30).
XP = the case's XP x score%, awarded once (the first solve). Replays keep the best score.
A second row (table case_work, same user and key) holds the rest: gates {id: [choices]}, board {grades, links},
theory, report and the trail (what happened when). A run started before the gates existed keeps going without them.
Answers, accepted spellings, gate results, traps and solutions stay here until the learner has earned them.
"""
import re
import unicodedata

import anvil.server
from anvil.tables import app_tables

from . import common as C
from . import Agents
from . import Reports
from . import cases_content as CC
from .cases_bias import BIAS_CASES
from .cases_fr import FR_CASES, SOURCES_FR
from .cases_season import SEASON_CASES
from .gates_content import gates_for, public_law

HINT_COST = 8
WRONG_COST = 4
MIN_SCORE = 30
TRAP_COST = 15
MAX_TRAIL = 300
INFO = ("id", "num", "title", "codename", "level", "xp", "minutes", "teaser", "client", "brief", "exhibits", "sources", "module")
GRADE = re.compile(r"^[A-F][1-6]$")

SAY = {  # every message a learner can meet, in both languages (French cases: case["lang"] == "fr")
    "no_case": ("That case file doesn't exist.", "Ce dossier n'existe pas."),
    "no_source": ("That source isn't available in this case.", "Cette source n'est pas offerte dans ce dossier."),
    "empty": ("Type something to search for.", "Écrivez quelque chose à chercher."),
    "slow": ("The terminal is overheating. Take a short break and try again.", "Le terminal surchauffe. Faites une courte pause et réessayez."),
    "slow2": ("Easy, agent. Try again in a little while.", "Doucement. Réessayez dans un moment."),
    "gate": ("Decide first: is this method right here?", "Décidez d'abord : cette méthode est-elle justifiée ici?"),
    "theory": ("Write down your first theory before you search.", "Notez d'abord votre première hypothèse."),
    "pin": ("Find that document before you pin it.", "Trouvez ce document avant de l'épingler."),
    "no_q": ("That question doesn't exist.", "Cette question n'existe pas."),
    "cracked": ("You've already cracked that one.", "Vous avez déjà trouvé celle-là."),
    "no_hints": ("No more hints for this question. Trust your instincts.", "Plus d'indices pour cette question. Fiez-vous à votre instinct."),
    "no_answer": ("Type your answer first.", "Écrivez d'abord votre réponse."),
    "no_option": ("Pick one of the options.", "Choisissez une des options."),
    "decided": ("You've already decided that.", "Cette décision est déjà prise."),
    "later": ("Answer the questions first, then name your conclusion.", "Répondez d'abord aux questions, puis donnez votre conclusion."),
}


def say(case, key):
    return C.fail(SAY[key][1 if case and case.get("lang") == "fr" else 0])


# ------------------------------------------------------------------------------------------- which case, for whom
def month_now():
    return C.now().strftime("%Y-%m")


def season_open(case):
    return case["month"] <= month_now()


def season_over(case):
    return case["month"] < month_now()


def month_after(month):
    y, m = int(month[:4]), int(month[5:])
    return "%04d-%02d-01" % (y + (m == 12), m % 12 + 1)


def built_in(case_id):
    """A case of the app's own by its id. A season case only from its month on."""
    for c in CC.CASES + BIAS_CASES + FR_CASES:
        if c["id"] == case_id:
            return c
    return next((c for c in SEASON_CASES if c["id"] == case_id and season_open(c)), None)


def resolve(case_id, me):
    """The case behind an address for this person, or None (missing, not theirs, not open yet)."""
    if not isinstance(case_id, str) or len(case_id) > 60:
        return None
    base, _at, code = case_id.partition("@")
    task = None
    if code:
        from . import Classroom  # Classroom imports this module
        task = Classroom.member_task(me, code)
        if task is None or task["case_id"] != base:
            return None
    kind, case = "own", None
    if base.startswith("x"):
        from . import Studio
        case = Studio.playable(base, None if task else me)
    else:
        case = built_in(base)
        kind = (case or {}).get("set", "cabinet")
    if case is None:
        return None
    return {"key": case_id, "case": case, "kind": kind, "task": task,
            "xp": 0 if task or kind == "own" or (kind == "season" and season_over(case)) else int(case.get("xp") or 0),
            "secret": kind == "season" and not season_over(case)}


# ------------------------------------------------------------------------------------------- matching
def _fold(s):
    """Lower case without accents, so "Érables" and "erables" are the same word."""
    return "".join(ch for ch in unicodedata.normalize("NFKD", s or "") if not unicodedata.combining(ch)).lower()


def _norm(s):
    return re.sub(r"[^a-z0-9]", "", _fold(s))


def _words(s):
    out = set()
    for w in re.findall(r"[a-z0-9]+", _fold(s)):
        out.add(w)
        if len(w) > 3 and w.endswith("s"):
            out.add(w[:-1])
    return out


def _compacts(s):
    return {_norm(chunk) for chunk in (s or "").split()} | {_norm(s)}


def matches(doc, query):
    words, compacts = _words(query), _compacts(query)
    hits = 0
    for key in doc["keys"]:
        kw = _words(key)
        if (kw and kw <= words) or _norm(key) in compacts:
            hits += 1
    return hits


def check_answer(question, answer):
    a = _norm(answer)
    if not a or len(a) > 60:
        return False
    return any(_norm(x) and _norm(x) in a for x in question["accept"])


# ------------------------------------------------------------------------------------------- runs
def _run(me, cx, create=False):
    r = app_tables.case_runs.get(user=me, case_id=cx["key"])
    if r is None and create:
        r = app_tables.case_runs.add_row(user=me, case_id=cx["key"], found=[], pinned=[], answers={}, hints={}, wrong=0, searches=0,
                                         status="open", score=0, xp=0, started=C.now(), updated=C.now(), is_demo=False)
    return r


def work_table():
    try:
        return app_tables.case_work
    except AttributeError:  # the table is added when the owner accepts the new schema; until then cases run without it
        return None


def _work(me, key, create=False, run=None):
    t = work_table()
    if t is None:
        return None
    w = t.get(user=me, case_id=key)
    if w is None and create:
        old = run is not None and int(run["searches"] or 0) > 0
        w = t.add_row(user=me, case_id=key, gates={"_off": True} if old else {}, board={}, theory={}, report={}, trail=[], updated=C.now())
    return w


def work_dict(w, run=None):
    """The work row as plain data. No row: the gates are off for a run that began without them, or without the table."""
    if w is None:
        off = work_table() is None or bool(run is not None and int(run["searches"] or 0) > 0)
        return {"gates": {"_off": True} if off else {}, "board": {}, "theory": {}, "report": {}, "trail": []}
    return {k: (w[k] or ([] if k == "trail" else {})) for k in ("gates", "board", "theory", "report", "trail")}


def _note(w, kind, text="", docs=()):
    """One line in the trail: how the learner reasoned, in order (the instructor reads it for class work)."""
    if w is None:
        return
    trail = list(w["trail"] or [])
    trail.append({"t": C.iso(C.now()), "k": kind, "x": C.text(text, 200), "d": list(docs)[:12]})
    w.update(trail=trail[-MAX_TRAIL:], updated=C.now())


# ------------------------------------------------------------------------------------------- gates, traps, strings
def _gate(case, gid):
    return next((g for g in gates_for(case) if g["id"] == gid), None)


def _option(gate, oid):
    return next((o for o in gate["options"] if o["id"] == oid), None)


def _choice(gate, gates):
    """The option now in force (the last one chosen), or None."""
    picks = gates.get(gate["id"]) or []
    return _option(gate, picks[-1]) if picks else None


def gates_view(case, gates):
    """What the learner may see: the facts and the law from the start, results and reasons after the decision."""
    if gates.get("_off"):
        return []
    out = []
    for g in gates_for(case):
        o = _choice(g, gates)
        item = {"id": g["id"], "src": g["src"], "title": g["title"], "ask": g["ask"], "facts": g["facts"],
                "law": public_law(g["law"]), "options": [{"id": x["id"], "text": x["text"]} for x in g["options"]],
                "choice": o["id"] if o else None, "done": bool(o and o["effect"] != "closed")}
        if o:
            item.update(effect=o["effect"], cost=o["cost"], result=o["result"], why=g["why"] if o["effect"] != "closed" else "")
        out.append(item)
    return out


def tainted(case, gates):
    """Documents a too wide method made unusable: they can't hold up an answer or a report."""
    out = []
    for g in ([] if gates.get("_off") else gates_for(case)):
        o = _choice(g, gates)
        if o and o["effect"] == "taint":
            out += [d for d in g["taint"] if d not in out]
    return out


def _gate_cost(case, gates):
    if gates.get("_off"):
        return 0
    return sum(o["cost"] for o in (_choice(g, gates) for g in gates_for(case)) if o)


def _blocked(case, source, gates):
    """The gate that still stands in front of this source, or None."""
    if gates.get("_off"):
        return None
    for g in gates_for(case):
        if g["src"] == source:
            o = _choice(g, gates)
            if o is None or o["effect"] == "closed":
                return g["id"]
    return None


def _score(case, r, work):
    trap = case.get("trap")
    final = (work["theory"] or {}).get("final")
    wrong_end = TRAP_COST if trap and final and final != trap["right"] else 0
    return max(MIN_SCORE, 100 - HINT_COST * sum((r["hints"] or {}).values()) - WRONG_COST * int(r["wrong"] or 0)
               - _gate_cost(case, work["gates"]) - wrong_end)


def _finished(case, answers, theory):
    return len(answers) == len(case["questions"]) and (not case.get("trap") or bool((theory or {}).get("final")))


TOKENS = re.compile(r"`([^`]+)`|\*\*([^*]+)\*\*")


def pivots(case, found):
    """Which find led to which: [from, to], where `from` is a document found earlier or "start" (briefing and exhibits)."""
    by_id = {d["id"]: d for d in case["docs"]}

    def tokens(texts):
        out = []
        for t in texts:
            out += [a or b for a, b in TOKENS.findall(t or "")]
        return out
    start = tokens(case["brief"]) + [x for e in case["exhibits"] for x in (e[1], *tokens([e[1]]))]
    known = [("start", start)]
    edges = []
    for i in found:
        d = by_id.get(i)
        if d is None:
            continue
        hit = next((src for src, toks in reversed(known) if any(matches(d, t) for t in toks)), "start")
        edges.append([hit, i])
        known.append((i, tokens([d["body"]]) + [str(m[1]) for m in d.get("meta") or []] + [d.get("url", "")]))
    return edges


def clean_board(case, found, board):
    """{grades {doc: "B2"}, links {doc: [question ids]}} with real, found documents and real questions only."""
    b = board if isinstance(board, dict) else {}
    qs = [q["id"] for q in case["questions"]] + (["trap"] if case.get("trap") else [])
    grades, links = b.get("grades"), b.get("links")
    grades, links = grades if isinstance(grades, dict) else {}, links if isinstance(links, dict) else {}
    return {"grades": {d: grades[d] for d in found if isinstance(grades.get(d), str) and GRADE.match(grades[d])},
            "links": {d: [q for q in qs if q in links[d]] for d in found if isinstance(links.get(d), list) and any(q in links[d] for q in qs)}}


def _theory_view(case, theory, solved):
    trap = case.get("trap")
    if not trap:
        return None
    t = theory or {}
    out = {"ask": trap["ask"], "options": [{"id": o[0], "text": o[1]} for o in trap["options"]],
           "first": t.get("first"), "final": t.get("final"), "sure": t.get("sure")}
    if solved and t.get("final"):
        out.update(right=trap["right"], obvious=trap["obvious"], name=trap["name"], tempting=trap["tempting"],
                   breaker=trap["breaker"], lesson=trap.get("lesson"), result=trap["result"].get(t["final"], ""))
    return out


def _doc(d, pinned=()):
    return {"id": d["id"], "src": d["src"], "title": d["title"], "url": d.get("url", ""), "date": d.get("date", ""),
            "body": d["body"], "meta": d.get("meta") or [], "pinned": d["id"] in pinned}


def _state(cx, r, work):
    case = cx["case"]
    found = list(r["found"] or []) if r else []
    pinned = list(r["pinned"] or []) if r else []
    answers = dict(r["answers"] or {}) if r else {}
    hints = dict(r["hints"] or {}) if r else {}
    by_id = {d["id"]: d for d in case["docs"]}
    status = r["status"] if r else "new"
    solved_once = bool(r and (r["xp"] or r["score"]))
    closed = solved_once or status == "solved"
    qs = []
    for q in case["questions"]:
        used = int(hints.get(q["id"], 0))
        qs.append({"id": q["id"], "text": q["text"], "answer": answers.get(q["id"]), "hints": q["hints"][:used],
                   "hints_left": len(q["hints"]) - used})
    out = {"status": status, "found": [_doc(by_id[i], pinned) for i in found if i in by_id], "pinned": pinned,
           "questions": qs, "score": _score(case, r, work) if r else 100 - _gate_cost(case, work["gates"]),
           "best": int(r["score"] or 0) if r else 0,
           "xp": int(r["xp"] or 0) if r else 0, "searches": int(r["searches"] or 0) if r else 0,
           "wrong": int(r["wrong"] or 0) if r else 0, "solved_once": solved_once,
           "debrief": case["debrief"] if closed and not cx["secret"] else None,
           "gates": gates_view(case, work["gates"]), "tainted": tainted(case, work["gates"]),
           "board": clean_board(case, found, work["board"]), "pivots": pivots(case, found),
           "theory": _theory_view(case, work["theory"], status == "solved"), "report": work["report"] or {}}
    if cx["kind"] == "season":
        out["solution_from"] = month_after(case["month"])
        if not cx["secret"]:
            out["solution"] = case["solution"]
            out["debrief"] = case["debrief"]
    return out


def _case_info(cx):
    case = cx["case"]
    info = {k: case.get(k) for k in INFO}
    info.update(id=cx["key"], kind=cx["kind"], lang=case.get("lang", "en"), xp=cx["xp"], trap=bool(case.get("trap")))
    if cx["task"] is not None:
        t = cx["task"]
        info["task"] = {"class": t["cls"]["name"], "note": t["note"] or "", "due": C.iso(t["due"]), "own": case["id"].startswith("x"),
                        "closed": t["status"] == "closed"}
    return info


def _sources(case):
    return SOURCES_FR if case.get("lang") == "fr" else CC.SOURCES


def _hits(case, source, query):
    scored = [(matches(d, query), i, d) for i, d in enumerate(case["docs"]) if d["src"] == source]
    return [d for s, _i, d in sorted([x for x in scored if x[0] > 0], key=lambda x: (-x[0], x[1]))]


def _open(case_id, create=False):
    """(me, cx, run, work row, work dict) for a member's call, or cx None."""
    me = C.require_user()
    cx = resolve(case_id, me)
    if cx is None:
        return me, None, None, None, None
    r = _run(me, cx)
    w = _work(me, cx["key"], create, r)
    if create and r is None:
        r = _run(me, cx, create=True)
    return me, cx, r, w, work_dict(w, r)


# ------------------------------------------------------------------------------------------- callables
def _card(c, r):
    return {"id": c["id"], "num": c["num"], "title": c["title"], "codename": c["codename"], "level": c["level"],
            "xp": c["xp"], "minutes": c["minutes"], "teaser": c["teaser"], "client": c["client"], "module": c["module"],
            "sources": c["sources"], "questions": len(c["questions"]), "status": (r["status"] if r else "new"),
            "solved": bool(r and (r["xp"] or r["score"])), "best": int(r["score"] or 0) if r else 0,
            "answered": len(r["answers"] or {}) if r else 0}


@anvil.server.callable(require_user=True)
def list_cases():
    """The cabinet (`cases`, the eight files) and the shelves beside it: bias traps, the season, French."""
    me = C.require_user()
    runs = {r["case_id"]: r for r in app_tables.case_runs.search(user=me)}
    solvers = {}
    for r in app_tables.case_runs.search():
        if r["xp"]:
            solvers[r["case_id"]] = solvers.get(r["case_id"], 0) + 1

    def card(c):
        return dict(_card(c, runs.get(c["id"])), solvers=solvers.get(c["id"], 0))
    season = []
    for c in SEASON_CASES:
        if season_open(c):
            season.append(dict(card(c), month=c["month"], over=season_over(c), solution_from=month_after(c["month"])))
        else:
            season.append({"month": c["month"], "locked": True, "level": c["level"], "minutes": c["minutes"], "num": c["num"]})
    return {"cases": [card(c) for c in CC.CASES], "sources": CC.SOURCES, "bias": [card(c) for c in BIAS_CASES],
            "season": season, "french": [card(c) for c in FR_CASES]}


@anvil.server.callable(require_user=True)
def get_case(case_id):
    _me, cx, r, _w, work = _open(case_id)
    if cx is None:
        return say(None, "no_case")
    return C.ok(case=_case_info(cx), sources=_sources(cx["case"]), state=_state(cx, r, work))


@anvil.server.callable(require_user=True)
def case_search(case_id, source, query):
    me, cx, r, w, work = _open(case_id, create=True)
    if cx is None:
        return say(None, "no_case")
    case = cx["case"]
    if source not in case["sources"]:
        return say(case, "no_source")
    query = C.text(query, 120)
    if len(_norm(query)) < 2:
        return say(case, "empty")
    if case.get("trap") and not work["theory"].get("first"):
        return say(case, "theory")
    gid = _blocked(case, source, work["gates"])
    if gid:
        return dict(say(case, "gate"), gate=gid)
    if C.rate_limited("case_search", 300, 3600):
        return say(case, "slow")
    hits = _hits(case, source, query)
    found = list(r["found"] or [])
    new = [d["id"] for d in hits if d["id"] not in found]
    r.update(found=found + new, searches=int(r["searches"] or 0) + 1, updated=C.now())
    _note(w, "search", "%s: %s" % (source, query), new)
    Agents.touch(me)
    pinned = list(r["pinned"] or [])
    return C.ok(results=[_doc(d, pinned) for d in hits], new=new, query=query, source=source, pivots=pivots(case, found + new))


@anvil.server.callable(require_user=True)
def case_gate(case_id, gate_id, option_id):
    """The law and ethics decision. "closed" may be thought over; the other choices stand and have consequences."""
    me, cx, r, w, work = _open(case_id, create=True)
    if cx is None:
        return say(None, "no_case")
    case = cx["case"]
    gate = None if work["gates"].get("_off") else _gate(case, gate_id)
    option = _option(gate, option_id) if gate else None
    if gate is None or option is None or w is None:
        return say(case, "no_option")
    now_in_force = _choice(gate, work["gates"])
    if now_in_force and now_in_force["effect"] != "closed":
        return say(case, "decided")
    gates = dict(work["gates"])
    gates[gate_id] = (list(gates.get(gate_id) or []) + [option_id])[-6:]
    w["gates"] = gates
    _note(w, "gate", "%s: %s" % (gate["title"], option["text"]))
    r["updated"] = C.now()
    Agents.touch(me)
    return C.ok(state=_state(cx, r, work_dict(w, r)))


@anvil.server.callable(require_user=True)
def case_pin(case_id, doc_id, flag):
    _me, cx, r, w, _wd = _open(case_id)
    if cx is None:
        return say(None, "no_case")
    if r is None or doc_id not in (r["found"] or []):
        return say(cx["case"], "pin")
    pinned = [p for p in (r["pinned"] or []) if p != doc_id]
    if flag:
        pinned.append(doc_id)
    r.update(pinned=pinned, updated=C.now())
    if flag:
        _note(w, "pin", "", [doc_id])
    return C.ok(pinned=pinned)


@anvil.server.callable(require_user=True)
def case_board(case_id, board):
    """Save how the learner weighs the evidence (letter for the source, number for the claim) and what each piece supports."""
    _me, cx, r, w, _wd = _open(case_id, create=True)
    if cx is None:
        return say(None, "no_case")
    clean = clean_board(cx["case"], list(r["found"] or []), board)
    if w is not None:
        before = (w["board"] or {}).get("links") or {}
        w.update(board=clean, updated=C.now())
        for d, qs in clean["links"].items():
            if qs != (before.get(d) or []):
                _note(w, "string", ", ".join(qs), [d])
    return C.ok(board=clean)


@anvil.server.callable(require_user=True)
def case_report(case_id, report):
    """Save the written report of this case (Reports.clean checks it against the documents really found)."""
    _me, cx, r, w, _wd = _open(case_id, create=True)
    if cx is None:
        return say(None, "no_case")
    clean = Reports.clean(report, list(r["found"] or []))
    if w is not None:
        first = not (w["report"] or {}).get("answer")
        w.update(report=clean, updated=C.now())
        if first and clean["answer"]:
            _note(w, "report", clean["answer"])
    return C.ok(report=clean)


def _close(me, cx, r, w, work, before):
    """Every answer is in (and the conclusion, for a trap): score, XP once, status."""
    score = _score(cx["case"], r, work)
    gained = 0
    if not r["xp"] and cx["xp"]:
        gained = int(round(cx["xp"] * score / 100.0))
        r.update(xp=gained)
    r.update(status="solved", score=max(score, int(r["score"] or 0)), finished=C.now())
    _note(w, "solved", str(score))
    Agents.award(me, gained)
    out = C.ok(correct=True, solved=True, xp_gained=gained, score=score, state=_state(cx, r, work_dict(w, r)))
    out.update(Agents.changes(me, before))
    return out


@anvil.server.callable(require_user=True)
def case_theory(case_id, stage, option_id, sure=None):
    """Bias traps: the first theory (before the first search) and the conclusion with how sure you are (after the questions)."""
    me, cx, r, w, work = _open(case_id, create=True)
    if cx is None:
        return say(None, "no_case")
    case, trap = cx["case"], cx["case"].get("trap")
    if not trap or option_id not in [o[0] for o in trap["options"]] or stage not in ("first", "final") or w is None:
        return say(case, "no_option")
    theory = dict(work["theory"])
    if theory.get(stage):
        return say(case, "decided")
    text = next(o[1] for o in trap["options"] if o[0] == option_id)
    if stage == "first":
        theory["first"] = option_id
        w["theory"] = theory
        _note(w, "theory", text)
        return C.ok(state=_state(cx, r, work_dict(w, r)))
    if len(r["answers"] or {}) < len(case["questions"]):
        return say(case, "later")
    theory.update(final=option_id, sure=_as_int(sure, 50, 100))
    before = Agents.snapshot(me)
    w["theory"] = theory
    _note(w, "conclusion", "%s (%d%%)" % (text, theory["sure"]))
    return _close(me, cx, r, w, work_dict(w, r), before)


@anvil.server.callable(require_user=True)
def case_hint(case_id, question_id):
    _me, cx, r, w, work = _open(case_id, create=True)
    if cx is None:
        return say(None, "no_case")
    case = cx["case"]
    q = next((x for x in case["questions"] if x["id"] == question_id), None)
    if q is None:
        return say(case, "no_q")
    if (r["answers"] or {}).get(q["id"]):
        return say(case, "cracked")
    hints = dict(r["hints"] or {})
    used = int(hints.get(q["id"], 0))
    if used >= len(q["hints"]):
        return say(case, "no_hints")
    hints[q["id"]] = used + 1
    r.update(hints=hints, updated=C.now())
    _note(w, "hint", q["text"])
    return C.ok(hint=q["hints"][used], hints=q["hints"][:used + 1], hints_left=len(q["hints"]) - used - 1, score=_score(case, r, work))


@anvil.server.callable(require_user=True)
def case_answer(case_id, question_id, answer):
    me, cx, r, w, work = _open(case_id, create=True)
    if cx is None:
        return say(None, "no_case")
    case = cx["case"]
    q = next((x for x in case["questions"] if x["id"] == question_id), None)
    if q is None:
        return say(case, "no_q")
    answer = C.text(answer, 80)
    if not _norm(answer):
        return say(case, "no_answer")
    answers = dict(r["answers"] or {})
    if answers.get(q["id"]):
        return C.ok(correct=True, already=True, state=_state(cx, r, work))
    if not check_answer(q, answer):
        r.update(wrong=int(r["wrong"] or 0) + 1, updated=C.now())
        _note(w, "wrong", "%s: %s" % (q["id"], answer))
        Agents.touch(me)
        return C.ok(correct=False, score=_score(case, r, work), state=_state(cx, r, work_dict(w, r)))
    answers[q["id"]] = answer
    r.update(answers=answers, updated=C.now())
    _note(w, "right", "%s: %s" % (q["id"], answer))
    before = Agents.snapshot(me)
    if _finished(case, answers, work["theory"]):
        return _close(me, cx, r, w, work, before)
    Agents.award(me, 0)
    out = C.ok(correct=True, solved=False, xp_gained=0, score=_score(case, r, work), state=_state(cx, r, work_dict(w, r)))
    out.update(Agents.changes(me, before))
    return out


@anvil.server.callable(require_user=True)
def case_reset(case_id):
    """Start the case again. A solved case keeps its XP and best score (a replay earns no new XP). The trail of class
    work stays, with a line that says the learner started again."""
    me, cx, r, w, work = _open(case_id)
    if cx is None:
        return say(None, "no_case")
    if r is None:
        return C.ok(state=_state(cx, None, work))
    r.update(found=[], pinned=[], answers={}, hints={}, wrong=0, searches=0, updated=C.now(),
             status="replay" if r["xp"] or r["score"] else "open")
    w = w or _work(me, cx["key"], create=True)
    if w is not None:
        w.update(gates={}, board={}, theory={}, report={}, trail=list(w["trail"] or []) if cx["task"] is not None else [])
        _note(w, "restart")
    return C.ok(state=_state(cx, r, work_dict(w, r)))


# ------------------------------------------------------------------------------------------- the training run (guests)
# Case file #1 and the first French case are open to everyone. A guest's run lives in their browser (the "trial" dict),
# and every call checks it again here: only real document ids, pins of found documents, answers that are right, hint
# counts within range, gate choices that exist. Nothing is saved for a guest. claim_trial() turns the run into a real
# case_runs row once they have an account.
TRIAL_CASES = ("c1", "f1")
MAX_TRIAL_WRONG = 50


def _trial_cx(case_id):
    case = built_in(case_id if case_id in TRIAL_CASES else "c1")
    return {"key": case["id"], "case": case, "kind": case.get("set", "cabinet"), "task": None, "xp": case["xp"], "secret": False}


def _as_list(v):
    return list(v) if isinstance(v, (list, tuple)) else []


def _as_dict(v):
    return dict(v) if isinstance(v, dict) else {}


def _as_int(v, low, high):
    try:
        return max(low, min(high, int(v)))
    except Exception:
        return low


def clean_trial(case, trial):
    """A guest's run, made safe: {found, pinned, answers, hints, wrong, searches, gates, board, report}."""
    t = _as_dict(trial)
    ids = [d["id"] for d in case["docs"]]
    found = []
    for i in _as_list(t.get("found")):
        if i in ids and i not in found:
            found.append(i)
    pinned = [i for i in found if i in _as_list(t.get("pinned"))]
    answers, hints = {}, {}
    given_answers, given_hints = _as_dict(t.get("answers")), _as_dict(t.get("hints"))
    for q in case["questions"]:
        a = given_answers.get(q["id"])
        if isinstance(a, str) and check_answer(q, a):
            answers[q["id"]] = C.text(a, 80)
        used = _as_int(given_hints.get(q["id"], 0), 0, len(q["hints"]))
        if used:
            hints[q["id"]] = used
    gates, given = {}, _as_dict(t.get("gates"))
    for g in gates_for(case):
        picks = [o for o in _as_list(given.get(g["id"])) if isinstance(o, str) and _option(g, o)][-6:]
        if picks:
            gates[g["id"]] = picks
    if t.get("found") and "gates" not in t:  # a run from before the gates carries on without them
        gates = {"_off": True}
    if given.get("_off") and found:
        gates = {"_off": True}
    return {"found": found, "pinned": pinned, "answers": answers, "hints": hints, "gates": gates,
            "board": clean_board(case, found, t.get("board")), "report": Reports.clean(t.get("report"), found),
            "wrong": _as_int(t.get("wrong", 0), 0, MAX_TRIAL_WRONG), "searches": _as_int(t.get("searches", 0), 0, 999)}


def _trial_work(t):
    return {"gates": t["gates"], "board": t["board"], "theory": {}, "report": t["report"], "trail": []}


def _trial_run(case, t):
    """The trial in the shape _state() reads from a case_runs row."""
    solved = len(t["answers"]) == len(case["questions"])
    started = t["found"] or t["answers"] or t["hints"]
    run = dict(t, xp=0, score=0, status="solved" if solved else ("open" if started else "new"))
    if solved:
        run["score"] = _score(case, run, _trial_work(t))
    return run


def _trial_reply(cx, t, **extra):
    """cx = the case in context (named so a `case=` reply field can ride along in extra)."""
    work = _trial_work(t)
    out = C.ok(trial=dict(t, case=cx["key"]), state=_state(cx, _trial_run(cx["case"], t), work), xp_waiting=0, **extra)
    if len(t["answers"]) == len(cx["case"]["questions"]):
        out["xp_waiting"] = int(round(cx["xp"] * _score(cx["case"], t, work) / 100.0))
    return out


@anvil.server.callable
def try_case(trial=None, case_id="c1"):
    """An open case for anyone (no account): the briefing and the guest's run rebuilt from their browser."""
    cx = _trial_cx(case_id)
    return _trial_reply(cx, clean_trial(cx["case"], trial), case=_case_info(cx), sources=_sources(cx["case"]))


@anvil.server.callable
def try_gate(gate_id, option_id, trial=None, case_id="c1"):
    cx = _trial_cx(case_id)
    case = cx["case"]
    t = clean_trial(case, trial)
    gate = None if t["gates"].get("_off") else _gate(case, gate_id)
    if gate is None or _option(gate, option_id) is None:
        return say(case, "no_option")
    current = _choice(gate, t["gates"])
    if current and current["effect"] != "closed":
        return say(case, "decided")
    t["gates"][gate_id] = (t["gates"].get(gate_id) or []) + [option_id]
    return _trial_reply(cx, t)


@anvil.server.callable
def try_search(source, query, trial=None, case_id="c1"):
    cx = _trial_cx(case_id)
    case = cx["case"]
    t = clean_trial(case, trial)
    if source not in case["sources"]:
        return say(case, "no_source")
    query = C.text(query, 120)
    if len(_norm(query)) < 2:
        return say(case, "empty")
    gid = _blocked(case, source, t["gates"])
    if gid:
        return dict(say(case, "gate"), gate=gid)
    if C.rate_limited("try_search", 150, 3600):
        return say(case, "slow")
    hits = _hits(case, source, query)
    new = [d["id"] for d in hits if d["id"] not in t["found"]]
    t["found"] = t["found"] + new
    t["searches"] = min(999, t["searches"] + 1)
    return _trial_reply(cx, t, results=[_doc(d, t["pinned"]) for d in hits], new=new, query=query, source=source)


@anvil.server.callable
def try_hint(question_id, trial=None, case_id="c1"):
    cx = _trial_cx(case_id)
    case = cx["case"]
    t = clean_trial(case, trial)
    q = next((x for x in case["questions"] if x["id"] == question_id), None)
    if q is None:
        return say(case, "no_q")
    if t["answers"].get(q["id"]):
        return say(case, "cracked")
    used = int(t["hints"].get(q["id"], 0))
    if used >= len(q["hints"]):
        return say(case, "no_hints")
    if C.rate_limited("try_hint", 60, 3600):
        return say(case, "slow2")
    t["hints"][q["id"]] = used + 1
    return _trial_reply(cx, t, hint=q["hints"][used], hints=q["hints"][:used + 1],
                        hints_left=len(q["hints"]) - used - 1, score=_score(case, t, _trial_work(t)))


@anvil.server.callable
def try_answer(question_id, answer, trial=None, case_id="c1"):
    cx = _trial_cx(case_id)
    case = cx["case"]
    t = clean_trial(case, trial)
    q = next((x for x in case["questions"] if x["id"] == question_id), None)
    if q is None:
        return say(case, "no_q")
    answer = C.text(answer, 80)
    if not _norm(answer):
        return say(case, "no_answer")
    if t["answers"].get(q["id"]):
        return _trial_reply(cx, t, correct=True, already=True, solved=False, score=_score(case, t, _trial_work(t)))
    if C.rate_limited("try_answer", 120, 3600):
        return say(case, "slow2")
    if not check_answer(q, answer):
        t["wrong"] = min(MAX_TRIAL_WRONG, t["wrong"] + 1)
        return _trial_reply(cx, t, correct=False, solved=False, score=_score(case, t, _trial_work(t)))
    t["answers"][q["id"]] = answer
    return _trial_reply(cx, t, correct=True, solved=len(t["answers"]) == len(case["questions"]), score=_score(case, t, _trial_work(t)))


@anvil.server.callable(require_user=True)
def claim_trial(trial):
    """Bank a guest's training run after they sign up or sign in: the answers are checked again, the counts clamped,
    and the run is written once. XP only if this account never solved that case before."""
    me = C.require_user()
    cx = _trial_cx(_as_dict(trial).get("case"))
    case = cx["case"]
    t = clean_trial(case, trial)
    if not t["found"] and not t["answers"]:
        return C.ok(saved=False)
    r = _run(me, cx)
    if r is not None and (r["xp"] or len(r["answers"] or {}) >= len(t["answers"])):
        return C.ok(saved=False, already=True)
    solved = len(t["answers"]) == len(case["questions"])
    r = r or _run(me, cx, create=True)
    before = Agents.snapshot(me)
    r.update(found=t["found"], pinned=t["pinned"], answers=t["answers"], hints=t["hints"], wrong=t["wrong"],
             searches=t["searches"], status="solved" if solved else "open", updated=C.now())
    w = _work(me, cx["key"], create=True)
    if w is not None:
        w.update(gates=t["gates"], board=t["board"], report=t["report"])
        _note(w, "claimed")
    gained = 0
    score = _score(case, r, _trial_work(t))
    if solved:
        gained = int(round(cx["xp"] * score / 100.0))
        r.update(xp=gained, score=score, finished=C.now())
    Agents.award(me, gained)
    out = C.ok(saved=True, solved=solved, xp_gained=gained, score=score, case=cx["key"], title=case["title"])
    out.update(Agents.changes(me, before))
    return out
