"""The report writer: answer first, facts apart from assessments, every line with its numbered sources.

One shape everywhere: {answer, statements [{text, kind "fact"|"assessment", docs [ids], conf ""|"low"|"moderate"|"high"}],
unknown, other}. Case files keep it with the run (Cases.case_report); a casebook investigation keeps it in report_drafts.
The page works out how much confidence the evidence carries (client_code/evidence.py) and warns when a line claims more.
"""
import anvil.server
from anvil.tables import app_tables

from . import common as C

MAX_LINES = 20


def clean(data, valid):
    d = data if isinstance(data, dict) else {}
    lines = []
    given = d.get("statements")
    for s in (given if isinstance(given, list) else [])[:MAX_LINES]:
        s = s if isinstance(s, dict) else {}
        docs = s.get("docs")
        lines.append({"text": C.text(s.get("text"), 400), "kind": "assessment" if s.get("kind") == "assessment" else "fact",
                      "docs": [x for x in valid if x in docs] if isinstance(docs, list) else [],
                      "conf": s.get("conf") if s.get("conf") in ("low", "moderate", "high") else ""})
    return {"answer": C.text(d.get("answer"), 500), "statements": [s for s in lines if s["text"] or s["docs"]],
            "unknown": C.text(d.get("unknown"), 800, multiline=True), "other": C.text(d.get("other"), 800, multiline=True)}


def _draft(inv, me):
    try:
        return app_tables.report_drafts.get(investigation=inv, user=me)
    except AttributeError:  # the table arrives with the new schema
        return None


@anvil.server.callable(require_user=True)
def get_report(inv_id):
    from . import Casebook
    me = C.require_user()
    inv = Casebook._own(inv_id, me)
    if inv is None:
        return C.fail("That investigation doesn't exist.")
    row = _draft(inv, me)
    ids = [x.get_id() for x in app_tables.leads.search(investigation=inv)]
    return C.ok(report=clean(row["data"] if row else {}, ids), saved=C.iso(row["updated"]) if row else None)


@anvil.server.callable(require_user=True)
def save_report(inv_id, data):
    from . import Casebook
    me = C.require_user()
    inv = Casebook._own(inv_id, me)
    if inv is None:
        return C.fail("That investigation doesn't exist.")
    report = clean(data, [x.get_id() for x in app_tables.leads.search(investigation=inv)])
    row = _draft(inv, me)
    if row is None:
        try:
            app_tables.report_drafts.add_row(investigation=inv, user=me, data=report, updated=C.now())
        except AttributeError:
            return C.fail("Reports can't be saved yet. Print or copy yours for now.")
    else:
        row.update(data=report, updated=C.now())
    return C.ok(report=report, saved=C.iso(C.now()))


def forget(inv):
    """An investigation is being deleted: its report goes too."""
    try:
        for row in app_tables.report_drafts.search(investigation=inv):
            row.delete()
    except AttributeError:
        pass
