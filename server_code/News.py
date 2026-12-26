"""The verification desk (content: news_content.py). Open to everyone; the page sends what it has done so far and the server
plays it again, so the truth of a claim is only told for checks that were made, and in full once the story is filed.

A signed-in player's first filing earns XP once; class work ("n1@TASK") is kept for the instructor and earns none.
"""
import anvil.server

from . import common as C
from . import Agents
from . import Cases
from . import news_content as NC

XP = 60


def _open(claim_id):
    """(claim, key, me) for an address like n1 or n1@TASKCODE; claim None when the caller may not open it."""
    me = C.me()
    base, _at, code = (claim_id if isinstance(claim_id, str) else "").partition("@")
    if code:
        from . import Classroom
        t = Classroom.member_task(me, code)
        if t is None or t["case_id"] != base:
            return None, None, me
    return NC.claim_by_id(base), claim_id, me


def _row(me, key, create=False):
    return Cases._work(me, key, create) if me is not None else None


def _done(claim, done):
    ids = [c["id"] for c in claim["checks"]]
    out = []
    for x in done if isinstance(done, list) else []:
        if x in ids and x not in out:
            out.append(x)
    return out


def _view(claim, done):
    checks = {c["id"]: c for c in claim["checks"]}
    used = sum(checks[x]["minutes"] for x in done)
    return {"id": claim["id"], "num": claim["num"], "title": claim["title"], "place": claim["place"], "deadline": claim["deadline"], "bulletin": claim["bulletin"],
            "claim": claim["claim"], "used": used, "left": max(0, claim["deadline"] - used),
            "checks": [{"id": c["id"], "label": c["label"], "minutes": c["minutes"], "text": c["text"] if c["id"] in done else None,
                        "shows": c["shows"] if c["id"] in done else [], "unfair": c.get("unfair") if c["id"] in done else None} for c in claim["checks"]],
            "pressure": [p[1] for p in claim["pressure"] if p[0] <= used],
            "statements": [{"id": s["id"], "text": s["text"]} for s in claim["statements"]],
            "decisions": [{"id": a, "text": b} for a, b in NC.DECISIONS]}


def grade(claim, done, ticks, decision):
    """40 for the decision, 40 for ticking exactly what the checks stand up, 20 for making the deadline, -10 per unfair check."""
    checks = {c["id"]: c for c in claim["checks"]}
    used = sum(checks[x]["minutes"] for x in done)
    late = used > claim["deadline"]
    lines, good = [], 0
    for s in claim["statements"]:
        ticked = s["id"] in ticks
        sources = [x for x in s["need"] if x in done]
        stands = s["truth"] is True and bool(sources)
        right = ticked == stands
        good += right
        why = ("Confirmed by your checks." if stands else "Your checks show it isn't so." if s["truth"] is False and sources else
               "True, but nothing you checked confirms it." if s["truth"] is True else "It isn't so, and one more check would have shown it." if s["truth"] is False else
               "Nobody can know this yet.")
        lines.append({"id": s["id"], "text": s["text"], "ticked": ticked, "right": right, "stands": stands, "why": why, "sources": [checks[x]["label"] for x in sources]})
    unfair = [checks[x]["unfair"] for x in done if checks[x].get("unfair")]
    proven = any(x["stands"] for x in lines) or decision == "hold"
    score = (40 if decision == claim["right"] and proven else 0) + int(round(40.0 * good / len(claim["statements"]))) + (0 if late else 20) - 10 * len(unfair)
    return {"score": max(0, score), "late": late, "used": used, "lines": lines, "unfair": unfair, "decision": decision, "right": claim["right"],
            "after": claim["after"][decision], "lesson": claim["lesson"], "lucky": decision == claim["right"] and not proven,
            "decision_text": dict(NC.DECISIONS)[decision], "right_text": dict(NC.DECISIONS)[claim["right"]]}


@anvil.server.callable
def news_list():
    me = C.me()
    out = []
    for c in NC.CLAIMS:
        w = _row(me, c["id"])
        rep = (w["report"] if w else None) or {}
        out.append({"id": c["id"], "num": c["num"], "title": c["title"], "place": c["place"], "deadline": c["deadline"], "claim": c["claim"],
                    "checks": len(c["checks"]), "best": rep.get("score") if rep.get("filed") else None})
    return {"claims": out}


@anvil.server.callable
def news_open(claim_id, done=None):
    claim, key, me = _open(claim_id)
    if claim is None:
        return C.fail("That story doesn't exist.")
    w = _row(me, key) if "@" in key else None
    if w is not None:  # class work goes on where the student left it, and a filed story stays filed
        done = (w["board"] or {}).get("done") or []
        if (w["report"] or {}).get("filed"):
            return C.ok(story=_view(claim, _done(claim, done)), filed=w["report"]["filed"])
    return C.ok(story=_view(claim, _done(claim, done)))


@anvil.server.callable
def news_check(claim_id, done, check_id):
    """Make one check: the clock runs, and what it shows comes back."""
    claim, key, me = _open(claim_id)
    if claim is None:
        return C.fail("That story doesn't exist.")
    if check_id not in [c["id"] for c in claim["checks"]]:
        return C.fail("Pick a check from the list.")
    if C.rate_limited("news_check", 200, 3600):
        return C.fail("Easy. Try again in a little while.")
    done = _done(claim, done)
    if "@" in key:
        w = _row(me, key, create=True)
        if (w["report"] or {}).get("filed"):
            return C.fail("You've already filed this story.")
        done = _done(claim, (w["board"] or {}).get("done"))
        if check_id not in done:
            w["board"] = {"done": done + [check_id]}
            Cases._note(w, "check", next(c["label"] for c in claim["checks"] if c["id"] == check_id))
    return C.ok(story=_view(claim, _done(claim, done + [check_id])))


@anvil.server.callable
def news_file(claim_id, done, ticks, decision):
    claim, key, me = _open(claim_id)
    if claim is None:
        return C.fail("That story doesn't exist.")
    if decision not in dict(NC.DECISIONS):
        return C.fail("Publish, publish a corrected story, or hold?")
    done, ticks = _done(claim, done), [x for x in (ticks if isinstance(ticks, list) else []) if isinstance(x, str)]
    task = "@" in key
    w = _row(me, key, create=True)
    if task:
        if (w["report"] or {}).get("filed"):
            return C.fail("You've already filed this story.")
        done = _done(claim, (w["board"] or {}).get("done"))
    result = grade(claim, done, ticks, decision)
    gained, extra = 0, {}
    if w is not None:
        before, rep = Agents.snapshot(me), dict(w["report"] or {})
        if task or not rep.get("filed") or result["score"] > rep.get("score", 0):
            rep.update(filed=result, score=result["score"])
        if not task and not rep.get("xp") and result["score"] >= 50:
            gained = int(round(XP * result["score"] / 100.0))
            rep["xp"] = gained
        w["report"] = rep
        Cases._note(w, "filed", result["decision_text"])
        Agents.award(me, gained)
        extra = Agents.changes(me, before)
    return C.ok(result=result, xp_gained=gained, **extra)
