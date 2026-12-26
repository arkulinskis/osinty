"""The classroom: a teacher's console and the students' side.

    classes (owner, name, code, status) -> class_members (cls, user, name) and class_tasks (cls, code, case_id, note, due)
    class_marks (task, member): four reasoning marks, a comment, and whether the student may see them
Who sees what:
  - A student joins with the class code and picks the name the class sees. Nothing else is asked, and nothing is public.
  - A teacher sees the work done on the tasks of their own class (runs keyed "<case>@<task code>"), never anything a student
    does elsewhere in the app, and never an email address.
  - Students don't see each other. Anybody else gets "doesn't exist".
Leaving a class, removing a student and deleting a class delete that work.
"""
import csv
import datetime as dt
import io
import secrets

import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables

from . import common as C
from . import Cases
from . import Lifetime
from . import news_content as NC
from .cases_bias import BIAS_CASES
from .cases_content import CASES
from .cases_fr import FR_CASES
from .gates_content import gates_for

ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"  # no 0/O, 1/I/L
FREE_CLASSES, FREE_STUDENTS = 1, 5
MAX_CLASSES, MAX_STUDENTS, MAX_TASKS = 20, 60, 40
CRITERIA = [("question", "Answers the question that was asked"), ("evidence", "Every claim rests on evidence that holds"),
            ("care", "Law, fairness and proportion"), ("doubt", "Says what isn't known")]


def _code(table, n):
    while True:
        code = "".join(secrets.choice(ALPHABET) for _ in range(n))
        if table.get(code=code) is None:
            return code


def _paid(user):
    return Lifetime.unlocked(user, was_free=True)


def _clean_code(code):
    return "".join(ch for ch in C.text(code, 20).upper() if ch in ALPHABET)


# ------------------------------------------------------------------------------------------- who may touch what
def _own_class(class_id, me):
    c = C.row_by_id(app_tables.classes, class_id)
    return c if c is not None and c["owner"] == me else None


def _member(cls, me):
    return app_tables.class_members.get(cls=cls, user=me)


def _own_task(code, me):
    t = app_tables.class_tasks.get(code=code) if isinstance(code, str) else None
    return t if t is not None and t["cls"] is not None and t["cls"]["owner"] == me else None


def member_task(me, code):
    """The task behind a code for a member of its class (or its teacher, trying it out). None for everybody else."""
    if me is None or not isinstance(code, str) or not code:
        return None
    try:
        t = app_tables.class_tasks.get(code=code)
    except AttributeError:
        return None
    if t is None or t["cls"] is None:
        return None
    return t if t["cls"]["owner"] == me or _member(t["cls"], me) is not None else None


# ------------------------------------------------------------------------------------------- the work behind a cell
def _total(case_id):
    c = next((x for x in CASES + BIAS_CASES + FR_CASES if x["id"] == case_id), None)
    if c is None and case_id.startswith("x"):
        from . import Studio
        c = Studio.playable(case_id, None)
    return len(c["questions"]) if c else 0


def _cell(task, user, marks):
    key = "%s@%s" % (task["case_id"], task["code"])
    w = Cases.work_table().get(user=user, case_id=key)
    out = {"status": "new", "score": 0, "answered": 0, "last": None, "report": False, "marked": marks is not None, "released": bool(marks and marks["released"])}
    if task["case_id"].startswith("n"):
        rep = (w["report"] if w else None) or {}
        if w:
            out.update(status="done" if rep.get("filed") else "open", score=int(rep.get("score") or 0), last=C.iso(w["updated"]))
        return out
    r = app_tables.case_runs.get(user=user, case_id=key)
    if r is None:
        return out
    out.update(status="done" if r["status"] == "solved" else "open", score=int(r["score"] or 0), answered=len(r["answers"] or {}),
               last=C.iso(max(x for x in (r["updated"], w["updated"] if w else None) if x)), report=bool(w and (w["report"] or {}).get("answer")))
    return out


def _task(t):
    return {"code": t["code"], "case": "%s@%s" % (t["case_id"], t["code"]), "news": t["case_id"].startswith("n"), "title": t["title"], "note": t["note"] or "",
            "due": C.iso(t["due"]), "status": t["status"], "questions": _total(t["case_id"])}


def _marks(row):
    if row is None:
        return None
    return {"marks": dict(row["marks"] or {}), "comment": row["comment"] or "", "released": bool(row["released"])}


def _tasks(cls):
    return sorted(app_tables.class_tasks.search(cls=cls), key=lambda t: t["created"])


def _wipe(task, user):
    """Delete one student's work on one task."""
    key = "%s@%s" % (task["case_id"], task["code"])
    for table in (app_tables.case_runs, app_tables.case_work):
        for r in table.search(user=user, case_id=key):
            r.delete()


def _wipe_member(m):
    for t in app_tables.class_tasks.search(cls=m["cls"]):
        _wipe(t, m["user"])
    for x in app_tables.class_marks.search(member=m):
        x.delete()
    m.delete()


# ------------------------------------------------------------------------------------------- callables: everybody signed in
@anvil.server.callable(require_user=True)
def my_classes():
    me = C.require_user()
    teaching = [{"id": c.get_id(), "name": c["name"], "code": c["code"], "status": c["status"], "students": len(app_tables.class_members.search(cls=c)),
                 "tasks": len(app_tables.class_tasks.search(cls=c))}
                for c in sorted(app_tables.classes.search(owner=me), key=lambda c: c["created"])]
    attending = []
    for m in app_tables.class_members.search(user=me):
        cls, tasks = m["cls"], []
        for t in _tasks(cls):
            marks = app_tables.class_marks.get(task=t, member=m)
            cell = _cell(t, me, marks)
            tasks.append(dict(_task(t), cell=cell, marks=_marks(marks) if marks is not None and marks["released"] else None))
        attending.append({"id": cls.get_id(), "name": cls["name"], "teacher": C.name_of(cls["owner"]), "as": m["name"], "tasks": tasks})
    return {"teaching": teaching, "attending": attending, "criteria": [{"id": a, "text": b} for a, b in CRITERIA],
            "limits": {"open": _paid(me), "classes": FREE_CLASSES, "students": FREE_STUDENTS}}


@anvil.server.callable(require_user=True)
def join_class(code, name):
    """Join with the class code, under the name the class will see. Asks for nothing else."""
    me = C.require_user()
    if C.rate_limited("join_class", 12, 600):
        return C.fail("Too many tries. Wait ten minutes, then check the code with your instructor.")
    name = C.text(name, 40)
    if len(name) < 2 or "@" in name:
        return C.fail("Choose the name your class will see, at least 2 characters. A first name or a nickname is fine, an email address isn't.")
    return _join(me, _clean_code(code), name)


@tables.in_transaction
def _join(me, code, name):
    cls = app_tables.classes.get(code=code) if len(code) == 6 else None
    if cls is None or cls["status"] != "open":
        return C.fail("No open class has that code. Check it with your instructor.")
    if cls["owner"] == me:
        return C.fail("This is your own class. Open its console instead.")
    mine = _member(cls, me)
    others = [m for m in app_tables.class_members.search(cls=cls) if m["user"] != me]
    if any((m["name"] or "").lower() == name.lower() for m in others):
        return C.fail("Somebody in this class already uses that name. Add an initial.")
    if mine is not None:
        mine["name"] = name
        return C.ok(name=cls["name"], id=cls.get_id())
    if len(others) >= (MAX_STUDENTS if _paid(cls["owner"]) else FREE_STUDENTS):
        return C.fail("This class is full. Please tell your instructor.")
    app_tables.class_members.add_row(cls=cls, user=me, name=name, joined=C.now())
    return C.ok(name=cls["name"], id=cls.get_id())


@anvil.server.callable(require_user=True)
def leave_class(class_id):
    """A student leaves: their name, their work for this class and its marks are deleted."""
    me = C.require_user()
    cls = C.row_by_id(app_tables.classes, class_id)
    m = _member(cls, me) if cls is not None else None
    if m is None:
        return C.fail("You aren't in that class.")
    _wipe_member(m)
    return C.ok()


# ------------------------------------------------------------------------------------------- callables: the teacher
@anvil.server.callable(require_user=True)
def create_class(name):
    me = C.require_user()
    name = C.text(name, 60)
    if len(name) < 2:
        return C.fail("Give the class a name.")
    have = len(app_tables.classes.search(owner=me))
    if have >= FREE_CLASSES and not _paid(me):
        return dict(C.fail("One class is free. More classes come with the instructor licence."), upgrade=True)
    if have >= MAX_CLASSES:
        return C.fail("You have %d classes. Delete an old one first." % MAX_CLASSES)
    row = app_tables.classes.add_row(owner=me, name=name, code=_code(app_tables.classes, 6), status="open", created=C.now())
    return C.ok(id=row.get_id(), code=row["code"])


@anvil.server.callable(require_user=True)
def update_class(class_id, changes):
    """Rename, open or close joining, or get a new code (the old one stops working)."""
    cls = _own_class(class_id, C.require_user())
    if cls is None:
        return C.fail("That class doesn't exist.")
    ch = changes if isinstance(changes, dict) else {}
    if "name" in ch:
        name = C.text(ch["name"], 60)
        if len(name) < 2:
            return C.fail("Give the class a name.")
        cls["name"] = name
    if ch.get("status") in ("open", "closed"):
        cls["status"] = ch["status"]
    if ch.get("new_code") is True:
        cls["code"] = _code(app_tables.classes, 6)
    return C.ok(name=cls["name"], code=cls["code"], status=cls["status"])


@anvil.server.callable(require_user=True)
def delete_class(class_id):
    cls = _own_class(class_id, C.require_user())
    if cls is None:
        return C.fail("That class doesn't exist.")
    for m in list(app_tables.class_members.search(cls=cls)):
        _wipe_member(m)
    for t in list(app_tables.class_tasks.search(cls=cls)):
        _wipe(t, cls["owner"])
        t.delete()
    cls.delete()
    return C.ok()


@anvil.server.callable(require_user=True)
def remove_student(class_id, member_id):
    cls = _own_class(class_id, C.require_user())
    m = C.row_by_id(app_tables.class_members, member_id)
    if cls is None or m is None or m["cls"] != cls:
        return C.fail("That student isn't in this class.")
    _wipe_member(m)
    return C.ok()


@anvil.server.callable(require_user=True)
def class_library():
    """What can be set as work: the app's cases, the newsroom claims and the teacher's own ready cases."""
    me = C.require_user()
    out = [{"id": c["id"], "title": c["title"], "group": g, "minutes": c["minutes"]}
           for g, cs in (("Case files", CASES), ("Bias traps", BIAS_CASES), ("En français", FR_CASES)) for c in cs]
    out += [{"id": c["id"], "title": c["title"], "group": "Newsroom", "minutes": 10} for c in NC.CLAIMS]
    out += [{"id": r["public_id"], "title": r["title"], "group": "Your own cases", "minutes": clean_minutes(r)}
            for r in app_tables.class_cases.search(owner=me, status="ready")]
    return {"items": out}


def clean_minutes(row):
    return int((row["data"] or {}).get("minutes") or 20)


@anvil.server.callable(require_user=True)
def assign_task(class_id, case_id, note="", due=""):
    me = C.require_user()
    cls = _own_class(class_id, me)
    if cls is None:
        return C.fail("That class doesn't exist.")
    item = next((x for x in class_library()["items"] if x["id"] == case_id), None)
    if item is None:
        return C.fail("Pick a case from the list.")
    if item["id"].startswith("x") and not _paid(me):
        return dict(C.fail("Writing and trying your own case is free. Setting it for a class comes with the instructor licence."), upgrade=True)
    if len(app_tables.class_tasks.search(cls=cls)) >= MAX_TASKS:
        return C.fail("This class has %d tasks. Remove an old one first." % MAX_TASKS)
    try:
        day = dt.date.fromisoformat(due) if due else None
    except (TypeError, ValueError):
        return C.fail("That date doesn't work. Use the calendar.")
    t = app_tables.class_tasks.add_row(cls=cls, code=_code(app_tables.class_tasks, 8), case_id=item["id"], title=item["title"], note=C.text(note, 300),
                                       due=day, status="open", created=C.now())
    return C.ok(task=_task(t))


@anvil.server.callable(require_user=True)
def remove_task(code):
    """Take a task away with everybody's work on it."""
    t = _own_task(code, C.require_user())
    if t is None:
        return C.fail("That task doesn't exist.")
    for m in app_tables.class_members.search(cls=t["cls"]):
        _wipe(t, m["user"])
    _wipe(t, t["cls"]["owner"])
    for x in app_tables.class_marks.search(task=t):
        x.delete()
    t.delete()
    return C.ok()


def _console(cls):
    tasks = _tasks(cls)
    marks = {(x["task"].get_id(), x["member"].get_id()): x for t in tasks for x in app_tables.class_marks.search(task=t)}
    rows = []
    for m in sorted(app_tables.class_members.search(cls=cls), key=lambda m: (m["name"] or "").lower()):
        rows.append({"id": m.get_id(), "name": m["name"], "joined": C.iso(m["joined"]),
                     "cells": {t["code"]: _cell(t, m["user"], marks.get((t.get_id(), m.get_id()))) for t in tasks}})
    return {"class": {"id": cls.get_id(), "name": cls["name"], "code": cls["code"], "status": cls["status"]}, "tasks": [_task(t) for t in tasks], "students": rows}


@anvil.server.callable(require_user=True)
def class_console(class_id):
    me = C.require_user()
    cls = _own_class(class_id, me)
    if cls is None:
        return C.fail("That class doesn't exist.")
    return C.ok(limits={"open": _paid(me), "students": FREE_STUDENTS}, **_console(cls))


@anvil.server.callable(require_user=True)
def class_work(code, member_id):
    """One student's work on one task: the trail, the board, the answers, the decisions, the report and the marks."""
    t = _own_task(code, C.require_user())
    m = C.row_by_id(app_tables.class_members, member_id)
    if t is None or m is None or m["cls"] != t["cls"]:
        return C.fail("That work doesn't exist.")
    out = {"task": _task(t), "student": m["name"], "member": m.get_id(), "criteria": [{"id": a, "text": b} for a, b in CRITERIA],
           "marks": _marks(app_tables.class_marks.get(task=t, member=m)), "cell": _cell(t, m["user"], None)}
    key = "%s@%s" % (t["case_id"], t["code"])
    w = Cases.work_table().get(user=m["user"], case_id=key)
    out["trail"] = list(w["trail"] or []) if w else []
    if t["case_id"].startswith("n"):
        out.update(kind="news", filed=(w["report"] if w else None) or {})
        return C.ok(**out)
    cx = Cases.resolve(key, m["user"])
    if cx is None:
        return C.fail("This case was taken down.")
    r = app_tables.case_runs.get(user=m["user"], case_id=key)
    st = Cases._state(cx, r, Cases.work_dict(w, r))
    titles = {d["id"]: d["title"] for d in cx["case"]["docs"]}
    out.update(kind="case", state=st, titles={d["id"]: titles[d["id"]] for d in st["found"]}, gates=len(gates_for(cx["case"])))
    return C.ok(**out)


@anvil.server.callable(require_user=True)
def mark_work(code, member_id, marks, comment="", release=False):
    t = _own_task(code, C.require_user())
    m = C.row_by_id(app_tables.class_members, member_id)
    if t is None or m is None or m["cls"] != t["cls"]:
        return C.fail("That work doesn't exist.")
    given = marks if isinstance(marks, dict) else {}
    clean = {k: given[k] for k, _text in CRITERIA if isinstance(given.get(k), int) and not isinstance(given.get(k), bool) and 0 <= given[k] <= 4}
    if release and len(clean) < len(CRITERIA):
        return C.fail("Give all four marks before the student sees them.")
    return _save_marks(t, m, clean, C.text(comment, 1500, multiline=True), bool(release))


@tables.in_transaction
def _save_marks(t, m, marks, comment, release):
    row = app_tables.class_marks.get(task=t, member=m)
    if row is None:
        row = app_tables.class_marks.add_row(task=t, member=m)
    row.update(marks=marks, comment=comment, released=release, updated=C.now())
    return C.ok(marks=_marks(row))


def _safe(v):
    """A cell a spreadsheet won't run as a formula."""
    s = "" if v is None else str(v)
    return "'" + s if s[:1] in ("=", "+", "-", "@", "\t") else s


@anvil.server.callable(require_user=True)
def class_csv(class_id):
    cls = _own_class(class_id, C.require_user())
    if cls is None:
        return C.fail("That class doesn't exist.")
    data = _console(cls)
    buf = io.StringIO()
    out = csv.writer(buf, lineterminator="\n")
    out.writerow(["Student", "Task", "Status", "Score", *[text for _k, text in CRITERIA], "Comment", "Shown to student"])
    names = {"new": "Not started", "open": "In progress", "done": "Finished"}
    for m in data["students"]:
        for t in _tasks(cls):
            cell, x = m["cells"][t["code"]], _marks(app_tables.class_marks.get(task=t, member=C.row_by_id(app_tables.class_members, m["id"]))) or {}
            out.writerow([_safe(m["name"]), _safe(t["title"]), names[cell["status"]], cell["score"] if cell["status"] == "done" else "",
                          *[(x.get("marks") or {}).get(k, "") for k, _t in CRITERIA], _safe(x.get("comment")), "yes" if x.get("released") else "no"])
    return C.ok(csv=buf.getvalue(), name="".join(ch if ch.isalnum() else "-" for ch in cls["name"].lower()).strip("-") or "class")
