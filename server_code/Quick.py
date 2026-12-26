"""Short quizzes outside the Academy: the French law module (#fr/droit) and Protect yourself. Open to everyone; a signed-in
person's first pass earns a little XP, once. Answers and reasons are sent only with a graded reply."""
import anvil.server

from . import common as C
from . import Agents
from . import Cases
from .cases_fr import DROIT, FR_CASES
from .gates_content import public_law
from .quick_content import QUIZZES

XP = 20


@anvil.server.callable
def quick_quiz(quiz_id):
    quiz = QUIZZES.get(quiz_id) if isinstance(quiz_id, str) else None
    if quiz is None:
        return C.fail("That quiz doesn't exist.")
    return C.ok(lang=quiz["lang"], questions=[{"q": q["q"], "options": q["options"]} for q in quiz["questions"]])


@anvil.server.callable
def quick_submit(quiz_id, picks):
    quiz = QUIZZES.get(quiz_id) if isinstance(quiz_id, str) else None
    if quiz is None:
        return C.fail("That quiz doesn't exist.")
    qs = quiz["questions"]
    if not isinstance(picks, list) or len(picks) != len(qs) or any(p is None for p in picks):
        return C.fail("Répondez à toutes les questions d'abord." if quiz["lang"] == "fr" else "Answer every question first.")
    marks = [{"right": p == q["answer"] and not isinstance(p, bool), "answer": q["answer"], "why": q["why"]} for p, q in zip(picks, qs)]
    score = sum(m["right"] for m in marks)
    out = C.ok(marks=marks, score=score, total=len(qs), passed=score * 3 >= len(qs) * 2, xp_gained=0)
    me = C.me()
    if me is not None and out["passed"]:
        w = Cases._work(me, "quiz-" + quiz_id, create=True)
        if w is not None and not (w["report"] or {}).get("xp"):
            before = Agents.snapshot(me)
            w["report"] = {"xp": XP}
            Agents.award(me, XP)
            out.update(xp_gained=XP, **Agents.changes(me, before))
    return out


@anvil.server.callable
def french_pack():
    """The #fr page: the three cases (their cards) and the law module, for anyone."""
    lessons = [{"title": x["title"], "body": x["body"], "law": public_law(x["law"])} for x in DROIT["lessons"]]
    return {"cases": [{k: c[k] for k in ("id", "num", "title", "level", "minutes", "teaser", "client")} for c in FR_CASES],
            "law": dict({k: DROIT[k] for k in ("title", "intro", "checked", "links")}, lessons=lessons)}
