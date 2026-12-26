"""Build-a-case: instructors write a case for their own class.

Rules checked here, every time: the case is fictional (the author says so, addresses and phone numbers must be the reserved
kind), it stays with its author and the classes it is set for, a student can report it, an admin can take it down.
There is no list or search of other people's cases. Table class_cases: owner, public_id "x....", title, data, status
(draft / ready / removed). check() returns {problems, tips, map}: problems stop a case from being set, the map shows how a
student can reach every document from the briefing.
"""
import re
import uuid

import anvil.server
from anvil.tables import app_tables

from . import common as C
from . import cases_content as CC
from .gates_content import LAW

MAX_CASES, MAX_DOCS, MAX_QUESTIONS = 30, 20, 6
RESERVED = ("example", "test", "invalid", "localhost")
FILES = ("jpg", "jpeg", "png", "gif", "webp", "pdf", "doc", "docx", "xls", "xlsx", "txt", "csv", "mp4", "mov", "mp3", "wav", "zip")
DOMAIN = re.compile(r"(?<![\w@])(?:[A-Za-z0-9-]+\.)+([a-z]{2,24})\b|@(?:[A-Za-z0-9-]+\.)+([a-z]{2,24})\b")
PHONE = re.compile(r"(?:\+?\d{1,3}[\s.-]?)?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}\b|\+\d[\d\s.()-]{7,}\d")
SAFE_PHONE = re.compile(r"555[\s.-]?01\d\d\b")
LEVELS = ("Rookie", "Gumshoe", "Operative", "Field Agent", "Detective")
REASONS = {"real": "It seems to be about a real person or place", "hurt": "It could hurt or mock someone", "other": "Something else"}


def _t(v, n=200, multi=False):
    return C.text(v, n, multiline=multi)


def _list(v, n):
    return [x for x in (v if isinstance(v, list) else [])[:n]]


def _d(v):
    return v if isinstance(v, dict) else {}


def clean(data):
    """The author's case in the exact shape the case engine plays (unknown fields dropped, sizes capped)."""
    d = _d(data)
    sources = [s for s in CC.SOURCES if s in _list(d.get("sources"), 10)] or ["web"]
    docs = []
    for i, x in enumerate(_list(d.get("docs"), MAX_DOCS)):
        x = _d(x)
        src = x.get("src") if x.get("src") in sources else sources[0]
        docs.append({"id": "d%d" % (i + 1), "src": src, "title": _t(x.get("title"), 120), "url": _t(x.get("url"), 160), "date": _t(x.get("date"), 40),
                     "body": _t(x.get("body"), 1500, True), "keys": [k for k in (_t(k, 60) for k in _list(x.get("keys"), 8)) if k], "meta": []})
    ids = [x["id"] for x in docs]
    questions = []
    for i, q in enumerate(_list(d.get("questions"), MAX_QUESTIONS)):
        q = _d(q)
        questions.append({"id": "q%d" % (i + 1), "text": _t(q.get("text"), 240), "accept": [a for a in (_t(a, 60) for a in _list(q.get("accept"), 6)) if a],
                          "hints": [h for h in (_t(h, 240) for h in _list(q.get("hints"), 2)) if h]})
    gates = []
    for i, g in enumerate(_list(d.get("gates"), 3)):
        g = _d(g)
        options = []
        for j, o in enumerate(_list(g.get("options"), 3)):
            o = _d(o)
            effect = o.get("effect") if o.get("effect") in ("open", "taint", "closed") else "open"
            options.append({"id": "o%d" % (j + 1), "text": _t(o.get("text"), 200), "effect": effect, "cost": 10 if effect == "taint" else 0, "result": _t(o.get("result"), 400)})
        facts = _list(g.get("facts"), 3) + ["", "", ""]
        gates.append({"id": "g%d" % (i + 1), "src": g.get("src") if g.get("src") in sources else "", "title": _t(g.get("title"), 100), "ask": _t(g.get("ask"), 400),
                      "facts": [_t(f, 240) for f in facts[:3]], "options": options,
                      "why": _t(g.get("why"), 400), "law": [k for k in _list(g.get("law"), 4) if k in LAW], "taint": [x for x in _list(g.get("taint"), MAX_DOCS) if x in ids]})
    return {"title": _t(d.get("title"), 100), "codename": (_t(d.get("codename"), 40) or "CLASSROOM").upper(), "level": d.get("level") if d.get("level") in LEVELS else "Rookie",
            "minutes": max(5, min(120, int(d["minutes"]) if str(d.get("minutes") or "").isdigit() else 20)), "teaser": _t(d.get("teaser"), 200), "client": _t(d.get("client"), 120),
            "brief": [b for b in (_t(b, 900, True) for b in _list(d.get("brief"), 4)) if b],
            "exhibits": [[_t(e[0], 60), _t(e[1], 160)] for e in _list(d.get("exhibits"), 8) if isinstance(e, list) and len(e) == 2 and (e[0] or e[1])],
            "sources": sources, "docs": docs, "questions": questions, "gates": gates,
            "debrief": [b for b in (_t(b, 1200, True) for b in _list(d.get("debrief"), 4)) if b]}


def _texts(case):
    yield from [case["title"], case["teaser"], case["client"], *case["brief"], *case["debrief"]]
    for e in case["exhibits"]:
        yield from e
    for d in case["docs"]:
        yield from [d["title"], d["url"], d["date"], d["body"], *d["keys"]]
    for q in case["questions"]:
        yield from [q["text"], *q["accept"], *q["hints"]]
    for g in case["gates"]:
        yield from [g["title"], g["ask"], *g["facts"], g["why"]]
        for o in g["options"]:
            yield from [o["text"], o["result"]]


def _reach(case):
    """Walk the case like a student: a document can be found once every word of one of its keys has been read somewhere."""
    from . import Cases
    seen = " ".join([case["title"], case["teaser"], case["client"], *case["brief"], *[x for e in case["exhibits"] for x in e]])
    steps, left, texts = [], list(case["docs"]), {"start": seen}
    while left:
        hit = None
        for d in left:
            for src, text in texts.items():
                key = next((k for k in d["keys"] if _readable(Cases, k, text)), None)
                if key:
                    hit = (d, src, key)
                    break
            if hit:
                break
        if hit is None:
            break
        d, src, key = hit
        left.remove(d)
        steps.append({"doc": d["id"], "from": src, "key": key})
        texts[d["id"]] = " ".join([d["title"], d["url"], d["date"], d["body"]])
    return steps, [d["id"] for d in left], texts


def _readable(Cases, key, text):
    words = Cases._words(key)
    return bool(words) and (words <= Cases._words(text) or Cases._norm(key) in Cases._compacts(text))


def check(case):
    from . import Cases
    problems, tips = [], []
    if len(case["title"]) < 3:
        problems.append("Give the case a title.")
    if not case["brief"]:
        problems.append("Write a briefing: who asks, and what do they want to know?")
    if len(case["docs"]) < 3:
        problems.append("Add at least three documents to find.")
    if not case["questions"]:
        problems.append("Add at least one question.")
    for d in case["docs"]:
        name = d["title"] or "Document %s" % d["id"][1:]
        if not d["title"] or not d["body"]:
            problems.append("%s: needs a title and a text." % name)
        if not d["keys"]:
            problems.append("%s: add the words a student types to find it." % name)
    for q in case["questions"]:
        name = "Question %s" % q["id"][1:]
        if not q["text"] or not q["accept"]:
            problems.append("%s: needs a text and at least one accepted answer." % name)
        if len(q["hints"]) < 2:
            tips.append("%s: write two hints, a gentle one and a plain one." % name)
        if q["accept"] and min(len(Cases._norm(a)) for a in q["accept"]) < 2:
            problems.append("%s: an accepted answer is too short, almost anything would match." % name)
    for g in case["gates"]:
        if len(g["options"]) < 2 or not g["ask"] or any(not o["text"] or not o["result"] for o in g["options"]):
            problems.append("Decision \"%s\": needs a question, and two or three options that each say what happens." % (g["title"] or g["id"]))
        elif not any(o["effect"] == "open" for o in g["options"]):
            problems.append("Decision \"%s\": one option must let the student go on properly." % (g["title"] or g["id"]))
    bad_sites, bad_phones = [], []
    for text in _texts(case):
        for m in DOMAIN.finditer(text or ""):
            tld = m.group(1) or m.group(2)
            if tld not in RESERVED and tld not in FILES and m.group(0) not in bad_sites:
                bad_sites.append(m.group(0))
        for m in PHONE.finditer(text or ""):
            if not SAFE_PHONE.search(m.group(0)):
                bad_phones.append(m.group(0).strip())
    if bad_sites:
        problems.append("Invented addresses only. End these with .example, which nobody can own: %s." % ", ".join(bad_sites[:5]))
    if bad_phones:
        problems.append("Use the phone numbers kept for fiction, 555-0100 to 555-0199, instead of %s." % ", ".join(bad_phones[:3]))
    steps, lost, texts = _reach(case)
    titles = {d["id"]: d["title"] or d["id"] for d in case["docs"]}
    for i in lost:
        problems.append("Nobody can find \"%s\": none of its search words can be read in the briefing or in a document found earlier." % titles[i])
    for q in case["questions"]:
        name = "Question %s" % q["id"][1:]
        if q["accept"] and not any(Cases._norm(a) in Cases._norm(t) for a in q["accept"] for k, t in texts.items() if k != "start"):
            problems.append("%s: no document a student can reach contains an accepted answer." % name)
        if any(Cases._norm(a) in Cases._norm(texts["start"]) for a in q["accept"]):
            tips.append("%s: the answer can already be read in the briefing." % name)
    if not case["gates"]:
        tips.append("Add a law and ethics decision: is this method right here?")
    if not case["debrief"]:
        tips.append("Write a debrief: what happened, and what should they remember?")
    return {"problems": problems, "tips": tips,
            "map": [{"doc": s["doc"], "title": titles[s["doc"]], "from": s["from"], "from_title": titles.get(s["from"], "The briefing"), "key": s["key"],
                     "src": next(d["src"] for d in case["docs"] if d["id"] == s["doc"])} for s in steps]}


# ------------------------------------------------------------------------------------------- rows
def _row(public_id):
    if not isinstance(public_id, str):
        return None
    try:
        return app_tables.class_cases.get(public_id=public_id)
    except AttributeError:
        return None


def _mine(public_id, me):
    row = _row(public_id)
    return row if row is not None and row["owner"] == me and row["status"] != "removed" else None


def playable(public_id, author):
    """The case for the engine. author = its writer (a preview); None = set as class work (the caller checked the class)."""
    row = _row(public_id)
    if row is None or row["status"] == "removed" or (author is not None and row["owner"] != author):
        return None
    case = clean(row["data"])
    if not case["docs"] or not case["questions"] or (author is None and row["status"] != "ready"):
        return None
    case.update(id=public_id, num=1, xp=0, module=None, set="own")
    for q in case["questions"]:
        q["hints"] = q["hints"] or ["Read the briefing again, word by word."]
    return case


def _brief(row):
    return {"id": row["public_id"], "title": row["title"] or "Untitled case", "status": row["status"], "updated": C.iso(row["updated"])}


@anvil.server.callable(require_user=True)
def studio_list():
    me = C.require_user()
    rows = sorted(app_tables.class_cases.search(owner=me), key=lambda r: r["updated"], reverse=True)
    return {"items": [_brief(r) for r in rows]}


@anvil.server.callable(require_user=True)
def studio_new(sample=False):
    me = C.require_user()
    if len(app_tables.class_cases.search(owner=me)) >= MAX_CASES:
        return C.fail("You have %d cases. Delete an old one first." % MAX_CASES)
    if C.rate_limited("studio_new", 20, 3600):
        return C.fail("That's a lot of new cases in an hour. Try again later.")
    data = clean(SAMPLE if sample else EMPTY)
    row = app_tables.class_cases.add_row(owner=me, public_id="x" + uuid.uuid4().hex[:10], title=data["title"], data=data, status="draft",
                                         created=C.now(), updated=C.now())
    return C.ok(id=row["public_id"])


@anvil.server.callable(require_user=True)
def studio_get(public_id):
    row = _mine(public_id, C.require_user())
    if row is None:
        return C.fail("That case doesn't exist.")
    case = clean(row["data"])
    return C.ok(case=case, status=row["status"], check=check(case), sources=CC.SOURCES, levels=list(LEVELS),
                law=[{"id": k, "text": v[0]} for k, v in LAW.items() if k not in ("prive", "harcele", "acces", "image", "media")])


@anvil.server.callable(require_user=True)
def studio_save(public_id, data):
    """Save the draft and say what is still missing. A ready case that now has a problem goes back to draft."""
    row = _mine(public_id, C.require_user())
    if row is None:
        return C.fail("That case doesn't exist.")
    case = clean(data)
    found = check(case)
    status = "draft" if found["problems"] else row["status"]
    row.update(data=case, title=case["title"], status=status, updated=C.now())
    return C.ok(check=found, status=status, saved=C.iso(C.now()))


@anvil.server.callable(require_user=True)
def studio_ready(public_id, fictional):
    row = _mine(public_id, C.require_user())
    if row is None:
        return C.fail("That case doesn't exist.")
    if fictional is not True:
        return C.fail("Please confirm that every person, company and place in this case is invented.")
    if check(clean(row["data"]))["problems"]:
        return C.fail("Fix the listed points first.")
    row.update(status="ready", updated=C.now())
    return C.ok(status="ready")


@anvil.server.callable(require_user=True)
def studio_delete(public_id):
    me = C.require_user()
    row = _mine(public_id, me)
    if row is None:
        return C.fail("That case doesn't exist.")
    if len(app_tables.class_tasks.search(case_id=public_id)):
        return C.fail("This case is set as class work. Remove it from the class first.")
    for r in app_tables.case_reports.search(case=row):
        r.delete()
    for r in list(app_tables.case_runs.search(user=me, case_id=public_id)) + list(app_tables.case_work.search(user=me, case_id=public_id)):
        r.delete()
    row.delete()
    return C.ok()


@anvil.server.callable(require_user=True)
def report_case(case_id, reason, details=""):
    """A student tells the admins about a case their instructor wrote."""
    from . import Cases
    me = C.require_user()
    cx = Cases.resolve(case_id, me)
    if cx is None or cx["kind"] != "own":
        return C.fail("That case file doesn't exist.")
    if reason not in REASONS:
        return C.fail("Pick a reason.")
    if C.rate_limited("report_case", 5, 3600):
        return C.fail("Thank you, we have your reports. We'll look at them.")
    app_tables.case_reports.add_row(case=_row(cx["case"]["id"]), user=me, reason=reason, details=C.text(details, 600, multiline=True), status="new", created=C.now())
    return C.ok()


@anvil.server.callable(require_user=True)
def admin_class_cases():
    """Cases written by instructors, reported ones first, with their text: only for moderation."""
    C.require_admin()
    out = []
    for row in app_tables.class_cases.search():
        reports = [{"reason": REASONS.get(r["reason"], r["reason"]), "details": r["details"] or "", "when": C.iso(r["created"])}
                   for r in app_tables.case_reports.search(case=row) if r["status"] == "new"]
        case = clean(row["data"])
        out.append(dict(_brief(row), author=C.name_of(row["owner"]), reports=reports,
                        text="\n\n".join([*case["brief"], *["%s: %s" % (d["title"], d["body"]) for d in case["docs"]]])[:6000]))
    out.sort(key=lambda x: (-len(x["reports"]), x["title"]))
    return {"items": out}


@anvil.server.callable(require_user=True)
def admin_class_case(public_id, action):
    C.require_admin()
    row = _row(public_id)
    if row is None or action not in ("remove", "restore", "keep"):
        return C.fail("That case doesn't exist.")
    if action != "keep":
        row.update(status="removed" if action == "remove" else "draft", updated=C.now())
    for r in app_tables.case_reports.search(case=row):
        r["status"] = "done"
    return C.ok(status=row["status"])


EMPTY = {"title": "", "sources": ["web", "social"], "brief": [], "docs": [{"src": "web"}, {"src": "web"}, {"src": "social"}],
         "questions": [{}], "exhibits": [], "gates": [], "debrief": []}
SAMPLE = {
    "title": "The Bakery Review", "codename": "SOURDOUGH", "level": "Rookie", "minutes": 15,
    "teaser": "A one-star review says the new bakery made ten people ill. The baker has never heard of them.",
    "client": "Noor Haddad, baker, Larkport",
    "brief": ["\"Someone called `crumbwatcher` wrote that ten people got ill after our opening day. Nobody called me, nobody came by. Is it true?\"",
              "Find out what the review rests on. Noor wants to answer it fairly, not to punish anyone."],
    "exhibits": [["Review", "\"Ten people ill after opening day!\" by crumbwatcher"], ["Photo in the review", "bread_mould.jpg"]],
    "sources": ["web", "social", "image", "records"],
    "docs": [
        {"src": "web", "title": "Review: Haddad's Bakery, one star", "url": "townbites.example/haddad", "date": "4 May 2026", "keys": ["haddad bakery", "crumbwatcher"],
         "body": "\"Opening day, 2 May: TEN people ill. See my photo `bread_mould.jpg`.\" It is the only review by this account."},
        {"src": "image", "title": "bread_mould.jpg: image analysis", "keys": ["bread_mould.jpg"], "body": "The same picture stands in an article about bread storage, published in 2021 on `kitchenlab.example`."},
        {"src": "web", "title": "How to store bread", "url": "kitchenlab.example/bread", "date": "2021", "keys": ["kitchenlab", "bread storage"], "body": "The photo shows a loaf kept in a plastic bag for two weeks."},
        {"src": "records", "title": "Food safety register: Larkport, May 2026", "date": "11 May 2026", "keys": ["haddad", "larkport bakery"], "body": "Haddad's Bakery: inspected on 6 May 2026, no complaints on file, grade A."},
        {"src": "social", "title": "@crumbwatcher on Chirp", "url": "chirp.example/crumbwatcher", "keys": ["crumbwatcher"], "body": "\"My aunt says someone's cousin felt sick. Everyone needs to know!!\" Posted on 3 May."}],
    "questions": [
        {"text": "In which year was the photo first published?", "accept": ["2021"], "hints": ["The image lab finds older copies.", "Search the file name from the review."]},
        {"text": "Which grade did the inspector give the bakery?", "accept": ["grade a", "a grade", "no complaints"], "hints": ["Inspections are public records.", "Search the baker's family name."]}],
    "gates": [{"src": "social", "title": "The person behind the review", "ask": "You could find out who crumbwatcher is and tell Noor.",
               "facts": ["Reading public posts is allowed.", "This may be a worried neighbour who believed a rumour.", "Noor needs to know if it's true, not who said it."],
               "options": [{"text": "Read the account's posts about the bakery, and leave the person alone", "effect": "open", "result": "You find the rumour, and Noor writes a calm answer with the inspection date."},
                           {"text": "Find out who it is and where they work", "effect": "taint", "result": "Noor's brother calls the reviewer's boss. Now there are two victims."},
                           {"text": "Don't look at the account", "effect": "closed", "result": "Then you can't tell a lie from a rumour. Decide again."}],
               "why": "Check the claim, not the person.", "law": ["public", "harass"], "taint": ["d5"]}],
    "debrief": ["The photo is from 2021, the inspection found nothing, and the ten people were one cousin of somebody's aunt. The reviewer probably believed it.",
                "Noor answers: \"We were inspected on 6 May, grade A. The photo comes from another site. Come and see our kitchen.\""],
}
