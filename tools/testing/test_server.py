"""Server tests against the strict mock of Anvil (tools/testing/mock).

    python tools/testing/test_server.py          -> prints ALL OK, or the first failure   (no -I: reads anvil.yaml)

call(name, ...) runs a server function the way the browser does: by name, with require_user enforced,
and the reply must be JSON (a datetime or a row in a reply fails here, like it would break the page).
Add tests for every new server function: the happy path, bad input, and someone who isn't allowed.
"""
import datetime as dt
import importlib
import json
import os
import pathlib
import shutil
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
_tmp = pathlib.Path(tempfile.mkdtemp())
shutil.copytree(PROJECT / "server_code", _tmp / "app")
(_tmp / "app" / "__init__.py").write_text("")
os.environ["ANVIL_APP_YAML"] = str(PROJECT / "anvil.yaml")  # the mock's tables follow the app's own schema
sys.path[:0] = [str(HERE / "mock"), str(_tmp)]
import anvil.server  # noqa: E402
import anvil.users  # noqa: E402
import anvil.secrets  # noqa: E402
anvil.secrets.SECRETS["admin_emails"] = "admin@example.com"  # the App Secret, faked
from anvil.tables import app_tables as T  # noqa: E402
M = {p.stem: importlib.import_module("app." + p.stem) for p in sorted((PROJECT / "server_code").glob("*.py"))}
now = dt.datetime.now(dt.timezone.utc)


def call(name, *args):
    r = anvil.server.call(name, *args)
    json.dumps(r)  # strict: must be JSON-able
    return r


def as_user(row):
    anvil.users.CURRENT[0] = row
    anvil.server.session.use(row.get_id() if row is not None else None)


def denied(name, *args):
    try:
        call(name, *args)
    except anvil.server.PermissionDenied:
        return True
    return False


def ok(r, msg=""):
    assert isinstance(r, dict) and r.get("ok"), (msg, r)
    return r


def bad(r, msg=""):
    assert isinstance(r, dict) and r.get("ok") is False and r.get("error"), (msg, r)
    return r


def person(email, name=None, **kw):
    return T.users.add_row(email=email, enabled=True, signed_up=now, display_name=name, **kw)


# ---------------------------------------------------------------------------------- accounts
admin = person("admin@example.com", "The Admin")
ana = person("ana@example.com", "Ana")
bob = person("bob@example.com")

as_user(None)
assert call("get_me") is None
assert denied("update_profile", "X")
as_user(admin)
assert call("get_me")["is_admin"] is True, "ADMIN_EMAILS become admins on first sign-in"
as_user(ana)
me = call("get_me")
assert me["name"] == "Ana" and me["is_admin"] is False
assert ana["last_seen"] is not None
as_user(bob)
assert call("get_me")["name"] == "Bob" and call("get_me")["public_name"].startswith("Agent "), "others never see a name made from the email"
bad(call("update_profile", " x "))
assert ok(call("update_profile", "  Bob   Stone "))["me"]["name"] == "Bob Stone"

# ---------------------------------------------------------------------------------- feedback
as_user(None)
bad(call("submit_feedback", "bug", "hi"))
ok(call("submit_feedback", "bug", "The button is broken", "guest@example.com", {"page": "#home", "evil": "x" * 9999}))
fb = T.feedback.search()[0]
assert fb["name"] == "Guest" and fb["email"] == "guest@example.com" and "evil" not in fb["context"] and fb["status"] == "new"
for i in range(4):
    ok(call("submit_feedback", "idea", "Idea number %d" % i))
bad(call("submit_feedback", "idea", "One too many this hour"), "rate limit")
as_user(ana)
ok(call("submit_feedback", "nonsense-kind", "Signed-in feedback"))
assert T.feedback.get(message="Signed-in feedback")["kind"] == "other"
assert denied("list_feedback")
as_user(admin)
lst = call("list_feedback")
assert lst["counts"]["new"] == 6 and len(lst["items"]) == 6
fid = lst["items"][0]["id"]
ok(call("set_feedback_status", fid, "done", "Fixed it"))
assert call("list_feedback", "done")["items"][0]["note"] == "Fixed it"
bad(call("set_feedback_status", fid, "weird"))
bad(call("set_feedback_status", "nope", "done"))
ok(call("delete_feedback", fid))
assert len(call("list_feedback")["items"]) == 5

# ---------------------------------------------------------------------------------- admin
as_user(ana)
for fn, args in [("admin_overview", ()), ("list_users", ()), ("set_admin", (bob.get_id(), True)), ("demo_load", ()), ("demo_remove", ())]:
    assert denied(fn, *args), fn
as_user(admin)
ov = call("admin_overview")
assert ov["users"] == 3 and ov["admins"] == 1 and ov["feedback_new"] == 5 and ov["demo"]["state"] == "never"
assert len(call("list_users")["users"]) == 3 and len(call("list_users", "bob")["users"]) == 1
ok(call("set_admin", bob.get_id(), True))
assert bob["is_admin"] is True
bad(call("set_admin", admin.get_id(), False), "can't remove your own admin")
ok(call("set_enabled", bob.get_id(), False))
assert bob["enabled"] is False
bad(call("set_enabled", admin.get_id(), False))
ok(call("set_enabled", bob.get_id(), True))
ok(call("set_admin", bob.get_id(), False))
assert bob["is_admin"] is False

# ---------------------------------------------------------------------------------- demo data
as_user(ana)
office = call("get_office")
assert M["DemoData"].state() == "loaded", "demo loads on first visit"
assert office["board"]["rows"][0]["name"] == "Maya Chen" and office["board"]["rows"][0]["demo"]
assert len(office["bulletins"]) == 3 and office["me"]["rank"] == "Rookie" and office["next_lesson"]["id"] == "m1l1"
assert office["next_case"]["id"] == "c1" and office["lessons_total"] == M["Agents"].TOTAL_LESSONS == 42
assert len(office["badges"]) == len(M["Agents"].BADGES) and not any(b["earned"] for b in office["badges"])
as_user(admin)
ok(call("demo_remove"))
assert M["DemoData"].state() == "removed" and not T.users.search(is_demo=True) and not T.progress.search()
as_user(ana)
call("get_office")
assert M["DemoData"].state() == "removed", "removed demo data doesn't come back by itself"
as_user(admin)
ok(call("demo_load"))
ok(call("demo_load"))
assert len(T.users.search(is_demo=True)) == len(M["DemoData"].DEMO_AGENTS), "reloading replaces the demo instead of doubling it"
assert len(T.bulletins.search()) == 3

# ---------------------------------------------------------------------------------- ranks
A = M["Agents"]
assert A.rank_info(0)["rank"] == "Rookie" and A.rank_info(119)["next"] == "Gumshoe"
assert A.rank_info(120)["rank"] == "Gumshoe" and A.rank_info(5000)["next"] is None and A.rank_info(5000)["pct"] == 100
LCm, CCm = M["lessons_content"], M["cases_content"]
max_xp = sum(40 for _ in LCm.all_lessons()) + sum(c["xp"] for c in CCm.CASES)
assert max_xp >= A.RANKS[-1][0], "the top rank must be reachable (%d XP available)" % max_xp

# ---------------------------------------------------------------------------------- daily briefing + streak
as_user(None)
assert denied("claim_briefing") and denied("get_office") and denied("get_dossier")
as_user(ana)
r = ok(call("claim_briefing"))
assert r["xp_gained"] == 5 and ana["xp"] == 5 and r["streak"] == 1
bad(call("claim_briefing"), "only once a day")
assert call("get_office")["briefing_done"] is True
ana["active_day"] = A.today() - dt.timedelta(days=1)
ana["streak"] = 2
A.touch(ana)
assert ana["streak"] == 3, "a day after yesterday continues the streak"
ana["active_day"] = A.today() - dt.timedelta(days=3)
A.touch(ana)
assert ana["streak"] == 1, "a gap resets the streak"

# ---------------------------------------------------------------------------------- academy
as_user(None)
assert denied("get_academy") and denied("get_lesson", "m1l1") and denied("submit_quiz", "m1l1", [0, 0, 0])
as_user(ana)
ac = call("get_academy")
assert len(ac["modules"]) == 14 and ac["total"] == 42 and ac["done"] == 0
le = ok(call("get_lesson", "m1l1"))
assert le["next"] == "m1l2" and le["prev"] is None and le["best"] is None
assert all("answer" not in q and "why" not in q for q in le["lesson"]["quiz"]), "answers never reach the browser before grading"
bad(call("get_lesson", "nope"))
bad(call("submit_quiz", "m1l1", [1]), "every question needs an answer")
bad(call("submit_quiz", "nope", [0, 0, 0]))
L1 = LCm.lesson_by_id("m1l1")[2]
right = [q["answer"] for q in L1["quiz"]]
wrong = [(a + 1) % len(q["options"]) for a, q in zip(right, L1["quiz"])]
r = ok(call("submit_quiz", "m1l1", wrong))
assert r["passed"] is False and r["xp_gained"] == 0 and r["score"] == 0 and not T.progress.search(user=ana)
need = -(-len(right) * 2 // 3)  # two thirds, rounded up
almost = right[:need - 1] + wrong[need - 1:]
assert ok(call("submit_quiz", "m1l1", almost))["passed"] is False, "one short of two thirds fails"
two = right[:need] + wrong[need:]
r = ok(call("submit_quiz", "m1l1", two))
assert r["passed"] and r["xp_gained"] == 30 and r["score"] == need
assert [b["id"] for b in r["badges"]] == ["first_lesson"], r["badges"]
r = ok(call("submit_quiz", "m1l1", right))
assert r["xp_gained"] == 10, "a better retake earns the difference"
r = ok(call("submit_quiz", "m1l1", right))
assert r["xp_gained"] == 0, "no XP twice"
ok(call("submit_quiz", "m1l1", [True, "x", None, 1.5]))  # junk answers are just wrong
assert ana["xp"] == 45 and call("get_academy")["done"] == 1
for m, i, lesson in LCm.all_lessons():
    for q in lesson["quiz"]:
        assert 0 <= q["answer"] < len(q["options"]) and q["why"], lesson["id"]
    assert len(lesson["quiz"]) >= 4 and lesson["body"] and lesson["steps"], lesson["id"]
    ex = lesson.get("example") or {}
    assert ex.get("title") and len(ex.get("steps") or []) >= 3, "every lesson has a worked example: %s" % lesson["id"]
    assert all(str(u).startswith("https://") for _t, u in lesson.get("sources") or []), lesson["id"]
    assert len({q["q"] for q in lesson["quiz"]}) == len(lesson["quiz"]), lesson["id"]
assert sum(len(x[2]["quiz"]) for x in LCm.all_lessons()) >= 160
assert all(le_m["id"] for le_m in LCm.MODULES) and len({x[2]["id"] for x in LCm.all_lessons()}) == 42
pub = ok(call("get_lesson", "m12l1"))["lesson"]
assert pub["example"]["steps"] and pub["mistakes"] and pub["sources"] and all("answer" not in q for q in pub["quiz"])

# every tool id a lesson mentions exists in the Field Kit library (client_code/os_data.py: TOOLS + GADGETS)
import re  # noqa: E402
kit_src = (PROJECT / "client_code" / "os_data.py").read_text(encoding="utf-8")
kit_ids = set(re.findall(r'"id": "([a-z0-9]+)"', kit_src))
missing = {t for _m, _i, lesson in LCm.all_lessons() for t in lesson["tools"] if t not in kit_ids}
assert not missing, "lesson tools missing from os_data.TOOLS / GADGETS: %s" % sorted(missing)

# ---------------------------------------------------------------------------------- case files
CS = M["Cases"]
for c in CCm.CASES:
    ids = [d["id"] for d in c["docs"]]
    assert len(ids) == len(set(ids)), c["id"]
    assert all(d["src"] in c["sources"] for d in c["docs"]), c["id"]
    assert all(len(q["hints"]) == 2 and q["accept"] for q in c["questions"]), c["id"]
    for q in c["questions"]:
        for acc in q["accept"]:
            assert CS.check_answer(q, acc), (c["id"], acc)
as_user(None)
assert denied("list_cases") and denied("get_case", "c1") and denied("case_search", "c1", "web", "cat")
as_user(ana)
lc = call("list_cases")
assert len(lc["cases"]) == 8 and lc["cases"][0]["status"] == "new" and lc["cases"][0]["solvers"] >= 1
g = ok(call("get_case", "c1"))
assert g["state"]["status"] == "new" and g["state"]["found"] == [] and '"accept"' not in json.dumps(g)
bad(call("get_case", "zzz"))
bad(call("case_search", "c1", "whois", "maple"), "source not in this case")
bad(call("case_search", "c1", "web", " "))
s1 = ok(call("case_search", "c1", "web", "found orange cat maple street"))
assert s1["results"][0]["id"] == "c1w1" and "c1w1" in s1["new"]
assert ok(call("case_search", "c1", "social", "joe"))["results"] == [], "a pivot doc needs its exact key"
s2 = ok(call("case_search", "c1", "social", "@lantern_joe"))
assert [d["id"] for d in s2["results"]] == ["c1s1"]
g1 = bad(call("case_search", "c1", "image", "IMG_4471.jpg"), "the gate comes first")
assert g1["gate"] == "home"
gv = ok(call("get_case", "c1"))["state"]["gates"]
assert gv[0]["law"] and "result" not in gv[0] and "why" not in gv[0] and all(set(o) == {"id", "text"} for o in gv[0]["options"]), "consequences come after the decision"
bad(call("case_gate", "c1", "home", "zzz"))
r = ok(call("case_gate", "c1", "home", "no"))
assert r["state"]["gates"][0]["result"] and not r["state"]["gates"][0]["done"]
bad(call("case_search", "c1", "image", "IMG_4471.jpg"), "still closed")
ok(call("case_gate", "c1", "home", "limit"))
bad(call("case_gate", "c1", "home", "all"), "a decision stands")
assert ok(call("case_search", "c1", "image", "IMG_4471.jpg"))["results"][0]["meta"]
assert len(ok(call("get_case", "c1"))["state"]["found"]) >= 3
ok(call("case_pin", "c1", "c1w1", True))
bad(call("case_pin", "c1", "c1i9", True), "can't pin what you haven't found")
assert ok(call("get_case", "c1"))["state"]["pinned"] == ["c1w1"]
ok(call("case_pin", "c1", "c1w1", False))
h = ok(call("case_hint", "c1", "q2"))
assert h["hint"] and h["hints_left"] == 1 and h["score"] == 92
ok(call("case_hint", "c1", "q2"))
bad(call("case_hint", "c1", "q2"), "only two hints")
bad(call("case_hint", "c1", "q9"))
r = ok(call("case_answer", "c1", "q1", "joe"))
assert r["correct"] is False and r["score"] == 80
bad(call("case_answer", "c1", "q1", "   "))
r = ok(call("case_answer", "c1", "q1", "@Lantern_Joe"))
assert r["correct"] and not r["solved"]
ok(call("case_answer", "c1", "q2", "Birch Lane"))
bad(call("case_hint", "c1", "q2"), "no hints for a cracked question")
before_xp = ana["xp"]
r = ok(call("case_answer", "c1", "q3", "his name is Joe"))
assert r["solved"] and r["xp_gained"] == 80 and ana["xp"] == before_xp + 80 and r["state"]["debrief"]
assert "first_case" in [b["id"] for b in r["badges"]]
run = T.case_runs.get(user=ana, case_id="c1")
assert run["status"] == "solved" and run["score"] == 80
ok(call("case_reset", "c1"))
assert run["status"] == "replay" and run["found"] == [] and run["xp"] == 80
for q in CCm.CASES[0]["questions"]:
    r = ok(call("case_answer", "c1", q["id"], q["accept"][0]))
assert r["solved"] and r["xp_gained"] == 0 and run["score"] == 100 and run["status"] == "solved", "replays keep the best score, no new XP"
as_user(bob)
assert ok(call("get_case", "c1"))["state"]["status"] == "new", "runs are per person"
assert ok(call("case_answer", "c2", "q1", "Marco Vidal"))["correct"]
bad(call("case_answer", "c2", "q9", "x"))
bad(call("case_reset", "zzz"))

# ---------------------------------------------------------------------------------- gates, board, traps, season, French
ALL = CCm.CASES + M["cases_bias"].BIAS_CASES + M["cases_season"].SEASON_CASES + M["cases_fr"].FR_CASES
St = M["Studio"]
for c in ALL:
    ids = [d["id"] for d in c["docs"]]
    assert len(ids) == len(set(ids)) and all(d["src"] in c["sources"] for d in c["docs"]), c["id"]
    for q in c["questions"]:
        assert all(CS.check_answer(q, a) for a in q["accept"]) and len(q["hints"]) == 2, (c["id"], q["id"])
    for g in M["gates_content"].gates_for(c):
        assert {o["effect"] for o in g["options"]} >= {"open"} and all(x in ids for x in g["taint"]) and (not g["src"] or g["src"] in c["sources"]), (c["id"], g["id"])
        assert all(k in M["gates_content"].LAW for k in g["law"]), (c["id"], g["law"])
    if c.get("trap"):
        assert all(x in ids for x in c["trap"]["breaker"]) and c["trap"]["right"] != c["trap"]["obvious"]
    if c not in CCm.CASES:  # every new case can really be solved: walk it with the words a learner has read
        steps, lost, texts = St._reach(dict(c, teaser=c["teaser"]))
        needed = [d["id"] for d in c["docs"] if d["id"] in lost and any(CS._norm(a) in CS._norm(d["body"] + d["title"] + str(d.get("meta"))) for q in c["questions"] for a in q["accept"])]
        body = " ".join([str(t) for t in texts.values()] + [str(d.get("meta")) for d in c["docs"] if d["id"] not in lost])
        for q in c["questions"]:
            assert any(CS._norm(a) in CS._norm(body) for a in q["accept"]), ("unreachable answer", c["id"], q["id"], lost)
        if lost:
            print("note: optional documents of", c["id"], lost)

cat = person("cat@example.com", "Cat")
as_user(cat)
lc = call("list_cases")
assert len(lc["bias"]) == 3 and len(lc["french"]) == 3 and len(lc["season"]) == 4
B1 = M["cases_bias"].BIAS_CASES[0]
raw = json.dumps(call("get_case", "b1"))
assert B1["trap"]["tempting"] not in raw and '"right"' not in raw and '"accept"' not in raw and B1["trap"]["result"]["porter"] not in raw
bad(call("case_search", "b1", "web", "marvo 7"), "the first theory comes before the first search")
bad(call("case_theory", "b1", "first", "zzz"))
ok(call("case_theory", "b1", "first", "porter"))
ok(call("case_search", "b1", "web", "marvo 7"))
bad(call("case_theory", "b1", "final", "sold", 90), "questions first")
for q in B1["questions"]:
    r = ok(call("case_answer", "b1", q["id"], q["accept"][0]))
assert not r["solved"] and '"right"' not in json.dumps(r) and r["state"]["debrief"] is None, "a trap closes with a conclusion"
r = ok(call("case_theory", "b1", "final", "porter", 95))
assert r["solved"] and r["score"] == 85 and r["state"]["theory"]["right"] == "sold" and r["state"]["theory"]["result"] and r["state"]["debrief"]
assert r["xp_gained"] == 170 and cat["xp"] == 170
bad(call("case_theory", "b1", "final", "sold", 95))
ok(call("case_reset", "b1"))
assert ok(call("get_case", "b1"))["state"]["theory"].get("right") is None, "a restart hides the lesson again"
# a tainted source: the document can't hold anything up
ok(call("case_gate", "c1", "home", "all"))
s = ok(call("get_case", "c1"))["state"]
assert s["tainted"] == ["c1i1"] and s["score"] == 90
ok(call("case_search", "c1", "web", "orange cat maple street"))
b = ok(call("case_board", "c1", {"grades": {"c1w1": "B2", "c1i1": "A1", "x": "B2"}, "links": {"c1w1": ["q1", "zz"], "nope": ["q1"]}}))["board"]
assert b == {"grades": {"c1w1": "B2"}, "links": {"c1w1": ["q1"]}}, b
ok(call("case_board", "c1", ["junk"]))
rep = ok(call("case_report", "c1", {"answer": "Joe has the cat", "statements": [{"text": "Posted on the board", "kind": "fact", "docs": ["c1w1", "c1s9"], "conf": "sure"}], "evil": 1}))["report"]
assert rep["statements"][0]["docs"] == ["c1w1"] and rep["statements"][0]["conf"] == "" and "evil" not in rep
assert [e["k"] for e in T.case_work.get(user=cat, case_id="c1")["trail"]][:2] == ["gate", "search"]
# a run from before the gates goes on without them
old = T.case_runs.add_row(user=cat, case_id="c3", found=["c3w1"], pinned=[], answers={}, hints={}, wrong=0, searches=4, status="open", score=0, xp=0, started=now, updated=now)
assert ok(call("get_case", "c3"))["state"]["gates"] == []
ok(call("case_search", "c3", "records", "anything here"))
assert ok(call("get_case", "c3"))["state"]["gates"] == [] and ok(call("case_reset", "c3"))["state"]["gates"], "a restart brings the gates in"
# the season: nothing before its month, the solution only afterwards
SE = M["cases_season"].SEASON_CASES
real_month = CS.month_now
CS.month_now = lambda: "2026-12"
lc = call("list_cases")["season"]
assert [bool(x.get("locked")) for x in lc] == [False, True, True, True] and "title" not in lc[1] and "teaser" not in lc[1]
bad(call("get_case", SE[1]["id"]), "January opens in January")
bad(call("case_answer", SE[1]["id"], "q1", "x"))
for q in SE[0]["questions"]:
    r = ok(call("case_answer", SE[0]["id"], q["id"], q["accept"][0]))
assert r["solved"] and r["xp_gained"] == 150 and r["state"]["debrief"] is None and "solution" not in r["state"] and r["state"]["solution_from"] == "2027-01-01"
CS.month_now = lambda: "2027-01"
s = ok(call("get_case", SE[0]["id"]))["state"]
assert s["solution"] and s["debrief"]
as_user(ana)
xp = ana["xp"]
assert ok(call("get_case", SE[0]["id"]))["state"]["solution"], "after the month everybody can read it"
for q in SE[0]["questions"]:
    r = ok(call("case_answer", SE[0]["id"], q["id"], q["accept"][0]))
assert r["solved"] and r["xp_gained"] == 0 and ana["xp"] == xp, "afterwards it is practice"
CS.month_now = real_month
# French: messages, accents, open to guests
as_user(None)
f = ok(call("try_case", None, "f1"))
assert f["case"]["lang"] == "fr" and f["sources"]["web"]["label"] == "Recherche web"
assert "dossier" in bad(call("try_search", "whois", "x", None, "f1"))["error"]
a = ok(call("try_search", "web", "chat trouve rue des erables", None, "f1"))
assert a["results"][0]["id"] == "f1w1"
assert bad(call("try_search", "image", "IMG_2207.jpg", a["trial"], "f1"))["gate"] == "maison"
t = ok(call("try_gate", "maison", "limite", a["trial"], "f1"))["trial"]
t = ok(call("try_search", "image", "IMG_2207.jpg", t, "f1"))["trial"]
for q in M["cases_fr"].FR_CASES[0]["questions"]:
    r = ok(call("try_answer", q["id"], q["accept"][0], t, "f1"))
    t = r["trial"]
assert r["solved"] and r["xp_waiting"] == 100
assert ok(call("try_case", {"gates": {"home": ["limit", 5, "evil"]}, "found": ["zz"]}))["trial"]["gates"] == {"home": ["limit"]}
assert ok(call("try_case", None, "c3"))["case"]["id"] == "c1", "only the open cases are open"
dan = person("dan@example.com", "Dan")
as_user(dan)
r = ok(call("claim_trial", t))
assert r["saved"] and r["case"] == "f1" and dan["xp"] == 100 and T.case_work.get(user=dan, case_id="f1")["gates"] == {"maison": ["limite"]}

# ---------------------------------------------------------------------------------- newsroom, quizzes, pictures
as_user(None)
nl = call("news_list")["claims"]
assert len(nl) == 3
raw = json.dumps(ok(call("news_open", "n1")))
assert "Senna viaduct" not in raw and '"truth"' not in raw and '"right"' not in raw and '"after"' not in raw
r = ok(call("news_check", "n1", [], "frame"))["story"]
assert r["used"] == 4 and "Senna viaduct" in json.dumps(r) and "Traffic is moving" not in json.dumps(r)
bad(call("news_check", "n1", [], "zz"))
bad(call("news_file", "n1", [], [], "maybe"))
bad(call("news_open", "n9"))
r = ok(call("news_file", "n1", ["frame", "cam"], ["bridge"], "fix"))
assert r["result"]["score"] == 100 and r["xp_gained"] == 0
guess = ok(call("news_file", "n1", [], ["bridge"], "fix"))["result"]
assert guess["score"] < 60 and guess["lucky"], "a right guess without a check isn't verification"
assert ok(call("news_file", "n2", ["photos", "brigade", "hospital", "air", "cousin"], ["fire", "windows"], "fix"))["result"]["late"]
as_user(dan)
xp = dan["xp"]
r = ok(call("news_file", "n3", ["archive", "minutes", "office"], ["real", "closed", "why"], "publish"))
assert r["result"]["score"] == 100 and r["xp_gained"] == 60 and dan["xp"] == xp + 60
assert ok(call("news_file", "n3", ["archive", "minutes", "office"], ["real", "closed", "why"], "publish"))["xp_gained"] == 0
QZ = M["quick_content"].QUIZZES
for qid, z in QZ.items():
    as_user(None)
    q = ok(call("quick_quiz", qid))
    assert "answer" not in json.dumps(q) and "why" not in json.dumps(q)
    bad(call("quick_submit", qid, [0]))
    right = [x["answer"] for x in z["questions"]]
    assert ok(call("quick_submit", qid, right))["passed"]
    assert not ok(call("quick_submit", qid, [(x + 1) % 3 for x in right]))["passed"]
    as_user(dan)
    assert ok(call("quick_submit", qid, right))["xp_gained"] == 20 and ok(call("quick_submit", qid, right))["xp_gained"] == 0
bad(call("quick_quiz", "nope"))
as_user(None)
assert len(call("french_pack")["law"]["lessons"]) == 3
P = M["Pictures"]
import math  # noqa: E402
up, az = P.sun(45, 80, 12)
assert abs(up - 45) < 1 and abs(az - 180) < 1, (up, az)
assert P.sun(45, 80, 9)[1] < 180 < P.sun(45, 80, 15)[1]
import xml.dom.minidom  # noqa: E402
for i in range(120):
    for kind in P.KINDS:
        p = P.picture("%s-t%d" % (kind, i))
        n = len(p["options"])
        assert 0 <= p["right"] < n and p["claimed"] != p["right"] and len(set(p["options"])) == n
        rows = p["table"]["rows"]
        if kind == "shadow":  # the table line of every option: only one fits length and direction
            by = {r[0]: r[1:] for r in rows}
            assert len({tuple(by[o]) for o in p["options"]}) == n, (i, by)
            tip = [(l * math.sin(math.radians(d)), l * math.cos(math.radians(d))) for h, l, d in p["sun"] if "%02d:00" % h in p["options"]]
            assert all(math.dist(a, b) > 0.8 for k, a in enumerate(tip) for b in tip[:k]), i
        elif kind == "weather":
            assert len({tuple(r[1:]) for r in rows}) == 5
        if i < 6:
            xml.dom.minidom.parseString(p["svg"]())
            xml.dom.minidom.parseString(p["proof"]())
day = ok(call("pictures_today"))
assert len(day["pictures"]) == 3 and all("right" not in p and "why" not in p and "claimed" not in p for p in day["pictures"])
bad(call("pictures_answer", "evil", 0))
bad(call("pictures_answer", day["pictures"][0]["seed"], 99))
assert ok(call("pictures_more", "signs"))["picture"]["kind"] == "signs"
as_user(dan)
xp = dan["xp"]
for p in day["pictures"]:
    r = ok(call("pictures_answer", p["seed"], P.picture(p["seed"])["right"]))
    assert r["correct"] and r["svg"]
assert r["xp_gained"] == 10 and dan["xp"] == xp + 10
assert ok(call("pictures_answer", day["pictures"][0]["seed"], 0))["xp_gained"] == 0 and len(ok(call("pictures_today"))["done"]) == 3

# ---------------------------------------------------------------------------------- the classroom
teach, s1, s2, stranger = person("prof@example.com", "Prof. Reyes"), person("lee.realname@example.com"), person("sam@example.com", "Sam Fullname"), person("stranger@example.com", "Stranger")
as_user(None)
for fn, args in [("my_classes", ()), ("join_class", ("ABCDEF", "X")), ("class_console", ("x",)), ("studio_list", ()), ("class_work", ("a", "b"))]:
    assert denied(fn, *args), fn
as_user(teach)
bad(call("create_class", " "))
cl = ok(call("create_class", "Journalism 101"))
cid = cl["id"]
assert len(cl["code"]) == 6
t1 = ok(call("assign_task", cid, "c1", "Read the gate twice", "2027-01-15"))["task"]
t2 = ok(call("assign_task", cid, "n1"))["task"]
bad(call("assign_task", cid, "zz"))
bad(call("assign_task", cid, "s2701"), "season cases aren't on the list")
bad(call("assign_task", cid, "c2", "", "soon"))
bad(call("join_class", cl["code"], "Prof"), "not your own class")
as_user(stranger)
for fn, args in [("class_console", (cid,)), ("update_class", (cid, {"name": "Mine"})), ("delete_class", (cid,)), ("assign_task", (cid, "c1")), ("class_csv", (cid,)),
                 ("remove_task", (t1["code"],)), ("get_case", (t1["case"],)), ("case_search", (t1["case"], "web", "cat")), ("news_open", (t2["case"],)), ("leave_class", (cid,))]:
    bad(call(fn, *args), fn)
as_user(s1)
bad(call("join_class", "ZZZZZZ", "Lee"))
bad(call("join_class", cl["code"], "lee@example.com"), "no email addresses as names")
ok(call("join_class", cl["code"].lower(), "Lee"))
as_user(s2)
bad(call("join_class", cl["code"], "lee"), "one name each")
ok(call("join_class", cl["code"], "Sam"))
as_user(s1)
att = call("my_classes")["attending"][0]
assert att["as"] == "Lee" and att["teacher"] == "Prof. Reyes" and len(att["tasks"]) == 2 and att["tasks"][0]["marks"] is None
xp = s1["xp"] or 0
ok(call("case_search", t1["case"], "web", "orange cat maple street"))
ok(call("case_gate", t1["case"], "home", "limit"))
for q in CCm.CASES[0]["questions"]:
    r = ok(call("case_answer", t1["case"], q["id"], q["accept"][0]))
assert r["solved"] and r["xp_gained"] == 0 and (s1["xp"] or 0) == xp, "class work earns no XP"
assert ok(call("get_case", "c1"))["state"]["status"] == "new", "class work and own cases are apart"
ok(call("news_check", t2["case"], ["cam", "police"], "frame"))
assert ok(call("news_open", t2["case"]))["story"]["used"] == 4, "the server keeps the list of checks for class work"
ok(call("news_file", t2["case"], ["cam"], ["bridge"], "fix"))
bad(call("news_file", t2["case"], [], [], "hold"), "filed once")
ok(call("case_gate", "c4", "follow", "limit"))
ok(call("case_search", "c4", "social", "grant"))
as_user(s2)
ok(call("case_search", t1["case"], "web", "orange cat"))
bad(call("class_console", cid), "a student isn't the teacher")
bad(call("class_work", t1["code"], "[1,2]"))
as_user(teach)
con = ok(call("class_console", cid))
raw = json.dumps(con)
assert [x["name"] for x in con["students"]] == ["Lee", "Sam"] and "@example.com" not in raw and "realname" not in raw.lower() and "Fullname" not in raw and "c4" not in raw
lee = con["students"][0]
assert lee["cells"][t1["code"]]["status"] == "done" and lee["cells"][t2["code"]]["status"] == "done" and con["students"][1]["cells"][t1["code"]]["status"] == "open"
work = ok(call("class_work", t1["code"], lee["id"]))
assert [e["k"] for e in work["trail"]][0] == "search" and work["state"]["gates"][0]["choice"] == "limit" and "@example.com" not in json.dumps(work)
assert ok(call("class_work", t2["code"], lee["id"]))["filed"]["score"]
bad(call("mark_work", t1["code"], lee["id"], {"question": 4}, "", True), "all four before release")
ok(call("mark_work", t1["code"], lee["id"], {"question": 4, "evidence": 3, "care": 9, "doubt": True}, "Draft"))
as_user(s1)
assert call("my_classes")["attending"][0]["tasks"][0]["marks"] is None, "marks stay with the teacher until released"
as_user(teach)
ok(call("mark_work", t1["code"], lee["id"], {"question": 4, "evidence": 3, "care": 4, "doubt": 2}, "=HYPERLINK(1)", True))
csvt = ok(call("class_csv", cid))["csv"]
assert "Lee" in csvt and "'=HYPERLINK" in csvt and "@example.com" not in csvt
as_user(s1)
assert call("my_classes")["attending"][0]["tasks"][0]["marks"]["marks"]["evidence"] == 3
as_user(teach)
other = person("other@example.com", "Other")
as_user(other)
cl2 = ok(call("create_class", "Another"))
bad(call("class_work", t1["code"], lee["id"]))
bad(call("mark_work", t1["code"], lee["id"], {}))
bad(call("remove_student", cl2["id"], lee["id"]), "someone else's student")

# ---------------------------------------------------------------------------------- build-a-case
as_user(teach)
sid = ok(call("studio_new", True))["id"]
sg = ok(call("studio_get", sid))
assert sg["check"]["problems"] == [], sg["check"]
assert len(sg["check"]["map"]) == 5
bad(call("assign_task", cid, sid), "a draft can't be set")
bad(call("studio_ready", sid, False), "the fiction rule must be confirmed")
draft = json.loads(json.dumps(sg["case"]))
draft["docs"][0]["body"] += " Call 514 555 0123 or 514-222-9876, see www.realshop.com and joe@gmail.com"
draft["docs"][2]["keys"] = ["zebra"]
sv = ok(call("studio_save", sid, draft))
probs = " ".join(sv["check"]["problems"])
assert "realshop.com" in probs and "gmail.com" in probs and "514-222-9876" in probs and "0123" not in probs and "How to store bread" in probs, probs
bad(call("studio_ready", sid, True))
ok(call("studio_save", sid, {"junk": [1, 2], "docs": "x", "questions": [None], "gates": [{"options": [1]}], "exhibits": [["a"]]}))
ok(call("studio_save", sid, sg["case"]))
assert ok(call("get_case", sid))["case"]["kind"] == "own", "the author can try a draft"
ok(call("studio_ready", sid, True))
own = ok(call("assign_task", cid, sid))["task"]
bad(call("studio_delete", sid), "in use")
for who in (stranger, s1):
    as_user(who)
    bad(call("get_case", sid), "only its author opens it by id")
    bad(call("studio_get", sid))
    bad(call("studio_save", sid, {}))
    assert call("studio_list")["items"] == []
as_user(stranger)
bad(call("get_case", own["case"]))
bad(call("report_case", own["case"], "real"))
as_user(s1)
raw = json.dumps(ok(call("get_case", own["case"])))
assert '"accept"' not in raw and "2021" not in raw and "bread storage" not in raw
bad(call("report_case", own["case"], "zz"))
ok(call("report_case", own["case"], "real", "This is my uncle's bakery"))
assert denied("admin_class_cases") and denied("admin_class_case", sid, "remove")
as_user(admin)
ac = call("admin_class_cases")["items"]
assert ac[0]["reports"][0]["details"].startswith("This is my uncle")
ok(call("admin_class_case", sid, "remove"))
as_user(s1)
bad(call("get_case", own["case"]), "taken down for everybody")
as_user(teach)
bad(call("studio_get", sid))
# leaving deletes the work
as_user(s1)
ok(call("leave_class", cid))
assert not T.case_runs.search(user=s1, case_id=t1["case"]) and T.case_runs.get(user=s1, case_id="c4") is not None
as_user(teach)
assert len(ok(call("class_console", cid))["students"]) == 1
# with the price on: one class of five is free, own cases for a class are paid, students never pay
LT = M["Lifetime"]
real_unlocked = LT.unlocked
LT.unlocked = lambda user=None, s=None, was_free=False: False
assert bad(call("create_class", "Second"))["upgrade"] and bad(call("assign_task", cid, "c2") if False else call("create_class", "Third"))["upgrade"]
as_user(admin)
ok(call("admin_class_case", sid, "restore"))
as_user(teach)
ok(call("studio_ready", sid, True))
assert bad(call("assign_task", cid, sid))["upgrade"]
for i in range(4):
    as_user(person("extra%d@example.com" % i))
    ok(call("join_class", cl["code"], "Extra %d" % i))
as_user(stranger)
assert "full" in bad(call("join_class", cl["code"], "Late"))["error"]
LT.unlocked = real_unlocked
as_user(teach)
ok(call("remove_task", own["code"]))
ok(call("delete_class", cid))
assert not T.class_members.search(cls=None) and not T.class_tasks.search(code=t1["code"]) and not T.class_marks.search()
ok(call("studio_delete", sid))

# ---------------------------------------------------------------------------------- casebook
as_user(None)
assert denied("list_investigations") and denied("create_investigation", "X")
as_user(ana)
assert call("list_investigations")["items"] == []
bad(call("create_investigation", " "))
inv = ok(call("create_investigation", "Who runs the shop?", "lumenhaus", "Find the owner"))["investigation"]
iid = inv["id"]
bad(call("add_lead", iid, {"kind": "person", "value": ""}))
l1 = ok(call("add_lead", iid, {"kind": "domain", "value": "shop.example", "grade": "b2", "source": "WHOIS"}))["lead"]
assert l1["grade"] == "B2" and l1["kind"] == "domain"
l2 = ok(call("add_lead", iid, {"kind": "hacker", "value": "Someone", "grade": "Z9"}))["lead"]
assert l2["kind"] == "note" and l2["grade"] == "", "unknown kinds and grades are cleaned"
assert (l1["x"], l1["y"]) != (l2["x"], l2["y"]), "new pins don't stack"
ok(call("update_lead", l2["id"], {"kind": "person", "value": "V. K.", "note": "director"}))
ok(call("move_lead", l2["id"], 99999, -5))
lead2 = T.leads.get_by_id(l2["id"])
assert lead2["x"] == 1400 - 180 and lead2["y"] == 0, "positions stay on the board"
bad(call("move_lead", l2["id"], "a", "b"))
link = ok(call("add_link", iid, l1["id"], l2["id"], "registrant"))["link"]
bad(call("add_link", iid, l2["id"], l1["id"]), "no duplicate strings")
bad(call("add_link", iid, l1["id"], l1["id"]))
ok(call("set_checklist", iid, "purpose", True))
bad(call("set_checklist", iid, "nope", True))
ok(call("update_investigation", iid, {"status": "closed", "title": "Renamed"}))
bad(call("update_investigation", iid, {"status": "weird"}))
got = ok(call("get_investigation", iid))
assert got["investigation"]["title"] == "Renamed" and got["investigation"]["checklist"] == {"purpose": True}
assert len(got["leads"]) == 2 and got["links"][0]["label"] == "registrant"
sample = ok(call("create_sample_investigation"))["investigation"]
sg = ok(call("get_investigation", sample["id"]))
lid = sg["leads"][0]["id"]
rp = ok(call("get_report", sample["id"]))["report"]
assert sample["status"] == "closed" and rp["answer"] and len(rp["statements"]) == 3 and all(x["docs"] for x in rp["statements"])
assert "lumenhaus" not in str((sg, rp)).lower(), "the sample gives away no case"
rp = ok(call("save_report", sample["id"], {"answer": "One network", "statements": [{"text": "Same tracker", "docs": [lid, "zz"], "conf": "high"}]}))
assert rp["report"]["statements"][0]["docs"] == [lid] and ok(call("get_report", sample["id"]))["report"]["answer"] == "One network"
as_user(bob)
bad(call("get_report", sample["id"]))
bad(call("save_report", sample["id"], {}))
as_user(ana)
assert len(sg["leads"]) == 7 and len(sg["links"]) == 6
earned = A.earned_badges(ana)
assert "casebook" in earned and "strings" in earned
as_user(bob)
bad(call("get_investigation", iid), "someone else's investigation is invisible")
bad(call("add_lead", iid, {"kind": "note", "value": "x"}))
bad(call("update_lead", l1["id"], {"value": "x"}))
bad(call("move_lead", l1["id"], 1, 1))
bad(call("delete_link", link["id"]))
bad(call("update_investigation", iid, {"title": "Mine now"}))
bad(call("set_checklist", iid, "purpose", False))
ok(call("delete_investigation", iid))
assert T.investigations.get_by_id(iid) is not None, "deleting someone else's investigation does nothing"
ok(call("delete_lead", l1["id"]))
assert T.leads.get_by_id(l1["id"]) is not None, "deleting someone else's lead does nothing"
bob_inv = ok(call("create_investigation", "Bob's file"))["investigation"]
bob_lead = ok(call("add_lead", bob_inv["id"], {"kind": "note", "value": "x"}))["lead"]
as_user(ana)
bad(call("add_link", iid, l1["id"], bob_lead["id"]), "can't string to someone else's lead")
ok(call("delete_lead", l2["id"]))
assert not T.links.search(investigation=T.investigations.get_by_id(iid)), "deleting a lead removes its strings"
ok(call("delete_investigation", iid))
assert T.investigations.get_by_id(iid) is None and not [x for x in T.leads.search() if x["investigation"] is None]

# ---------------------------------------------------------------------------------- dossier, leaderboard, kit
as_user(ana)
d = call("get_dossier")
assert d["cases_solved"] == 1 and d["lessons_done"] == 1 and len(d["ranks"]) == 7
assert d["board"]["my_place"] is not None
ok(call("set_board_hidden", True))
assert call("get_dossier")["board"]["my_place"] is None and all(not r["me"] for r in call("get_office")["board"]["rows"])
ok(call("set_board_hidden", False))
assert call("get_kit")["saved"] == []
bad(call("toggle_kit", "../evil", True))
bad(call("toggle_kit", 5, True))
for t in ["wayback", "tineye", "crtsh", "suncalc"]:
    ok(call("toggle_kit", t, True))
r = ok(call("toggle_kit", "yandex", True))
assert len(r["saved"]) == 5 and "kit5" in [b["id"] for b in r["badges"]]
assert ok(call("toggle_kit", "yandex", False))["saved"] == ["wayback", "tineye", "crtsh", "suncalc"]
as_user(None)
assert denied("get_kit") and denied("toggle_kit", "wayback", True) and denied("set_board_hidden", True)

# ---------------------------------------------------------------------------------- admin: training stats + bulletins
as_user(ana)
for fn, args in [("admin_training", ()), ("admin_bulletins", ()), ("post_bulletin", ("T", "B")), ("delete_bulletin", ("x",))]:
    assert denied(fn, *args), fn
as_user(admin)
tr = call("admin_training")
assert len(tr["lessons"]) == 42 and tr["cases"][0]["solved"] >= 2
bad(call("post_bulletin", "", "body"))
b = ok(call("post_bulletin", "New lesson!", "Module 9 is coming.", "weird"))["bulletin"]
assert b["kind"] == "note" and b["author"] == "The Admin"
assert call("admin_bulletins")["items"][0]["id"] == b["id"]
as_user(ana)
assert call("get_office")["bulletins"][0]["title"] == "New lesson!"
as_user(admin)
ok(call("delete_bulletin", b["id"]))
ok(call("delete_bulletin", "nope"))
ov = call("admin_overview")
assert ov["lessons_passed"] >= 1 and ov["cases_solved"] >= 1

# ---------------------------------------------------------------------------------- Privacy & Terms
if "legal_server" in M:
    as_user(ana)
    st = call("legal_state")
    assert st["signedIn"] and st["accepted_version"] is None
    ok(call("legal_accept", st["version"], "signup"))
    assert ana["legal_source"] == "signup" and call("legal_state")["accepted_version"] == st["version"]

# ---------------------------------------------------------------------------------- every callable is covered by a permission check
# A callable that changes data without require_user / a C.require_* check is a security hole. List the public ones here.
PUBLIC = {"log_client_error", "session_ping", "get_me", "submit_feedback", "legal_state", "legal_accept",
          "try_gate", "news_list", "news_open", "news_check", "news_file", "quick_quiz", "quick_submit", "french_pack",
          "pictures_today", "pictures_more", "pictures_answer",  # newsroom, short quizzes, French pack, picture drills: open to guests
          "try_case", "try_search", "try_hint", "try_answer", "get_chair", "submit_chair", "lifetime_status", "lifetime_confirm", "recordings_page", "recordings_all", "recording_link", "principle_for", "principles_all",}  # case #1 training run + the client chair: open to guests
for name, (f, need) in sorted(anvil.server.CALLABLES.items()):
    if name in PUBLIC:
        continue
    assert need, "%s is callable by anyone: add require_user=True (or list it in PUBLIC in test_server.py)" % name

print("ALL OK (%d server functions)" % len(anvil.server.CALLABLES))
