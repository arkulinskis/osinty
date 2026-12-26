import re

from anvil import *
import anvil.js
import anvil.server

from ._anvil_designer import StudioTemplate
from ... import evidence, os_kit, router, state


class Studio(StudioTemplate):
    """#studio: the cases you wrote. #studio/<id>: the editor. The map (the same 3D board as the case desk) shows how a
    student gets from the briefing to every document, and the list beside it says what still blocks the case.
    Cases are fictional by rule and stay private to the author and the classes they are set for.
    Server: Studio.py (studio_list, studio_new, studio_get, studio_save, studio_ready, studio_delete)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.case_id = args[0] if args else ""
        self.case: dict = {}
        d = anvil.server.call("studio_get", self.case_id) if self.case_id else {}
        self.list_part.visible = not self.case_id
        self.missing.visible = bool(self.case_id) and not d.get("ok")
        self.edit_part.visible = bool(self.case_id) and bool(d.get("ok"))
        if not self.case_id:
            items = anvil.server.call("studio_list")["items"]
            self.cases_panel.items = items
            self.no_cases.visible = not items
        elif d.get("ok"):
            self.sources, self.law, self.case = d["sources"], d["law"], d["case"]
            self.level_box.items = d["levels"]
            state.set_attr(self.try_link, "href", router.href("cases", self.case_id))
            self._fill()
            self._show(d["check"], d["status"])

    # ------------------------------------------------------------------ the list
    def _new(self, sample):
        r = state.call("studio_new", sample)
        if r:
            router.go("studio", r["id"])

    @handle("sample_button", "click")
    def sample_button_click(self, **event_args):
        self._new(True)

    @handle("blank_button", "click")
    def blank_button_click(self, **event_args):
        self._new(False)

    # ------------------------------------------------------------------ the form
    def _fill(self):
        c = self.case
        router.set_title(c["title"] or "New case")
        self.title_box.text, self.client_box.text, self.teaser_box.text = c["title"], c["client"], c["teaser"]
        self.level_box.selected_value, self.minutes_box.text = c["level"], c["minutes"]
        self.brief_box.text, self.debrief_box.text = "\n\n".join(c["brief"]), "\n\n".join(c["debrief"])
        self.exhibits_box.text = "\n".join("%s: %s" % (e[0], e[1]) for e in c["exhibits"])
        self._panel("docs", c["docs"])
        self._panel("questions", c["questions"])
        self._panel("gates", c["gates"])

    def _panel(self, kind, rows):
        if kind == "docs":
            self.docs_panel.items = [{"doc": x, "n": i + 1, "sources": self.sources, "host": self} for i, x in enumerate(rows)]
        elif kind == "questions":
            self.questions_panel.items = [{"q": x, "n": i + 1, "host": self} for i, x in enumerate(rows)]
        else:
            self.gates_panel.items = [{"gate": x, "n": i + 1, "sources": self.sources, "law": self.law, "host": self} for i, x in enumerate(rows)]

    def _comps(self, kind):
        return {"docs": self.docs_panel, "questions": self.questions_panel, "gates": self.gates_panel}[kind].get_components()

    def _rows(self, kind):
        return [getattr(c, "data")() for c in self._comps(kind)]

    def drop(self, kind, row):
        self._panel(kind, [r for c, r in zip(self._comps(kind), self._rows(kind)) if c is not row])

    @handle("add_doc_button", "click")
    def add_doc_button_click(self, **event_args):
        self._panel("docs", self._rows("docs") + [{}])

    @handle("add_question_button", "click")
    def add_question_button_click(self, **event_args):
        self._panel("questions", self._rows("questions") + [{}])

    @handle("add_gate_button", "click")
    def add_gate_button_click(self, **event_args):
        self._panel("gates", self._rows("gates") + [{}])

    def _data(self):
        docs = self._rows("docs")
        exhibits = []
        for line in (self.exhibits_box.text or "").split("\n"):
            if line.strip():
                label, _colon, value = line.partition(":")
                exhibits.append([label.strip(), value.strip()] if value.strip() else ["Exhibit", label.strip()])
        order = [k for k in self.sources if k in {d["src"] for d in docs}]

        def paras(text):
            return [x.strip() for x in re.split(r"\n\s*\n", text or "") if x.strip()]
        return {"title": self.title_box.text or "", "codename": self.case.get("codename"), "client": self.client_box.text or "", "teaser": self.teaser_box.text or "",
                "level": self.level_box.selected_value, "minutes": self.minutes_box.text, "brief": paras(self.brief_box.text), "debrief": paras(self.debrief_box.text),
                "exhibits": exhibits, "sources": order, "docs": docs, "questions": self._rows("questions"), "gates": self._rows("gates")}

    # ------------------------------------------------------------------ saving and checking
    def _show(self, check, status):
        n = self.dom_nodes
        n["status"].textContent = "Ready" if status == "ready" else "Draft"
        n["status"].className = "os-stamp " + ("good" if status == "ready" else "muted")
        n["problems"].innerHTML = "".join("<li>%s</li>" % os_kit.esc(x) for x in check["problems"])
        n["tips"].innerHTML = "".join("<li>%s</li>" % os_kit.esc(x) for x in check["tips"])
        self.problems_part.visible, self.tips_part.visible = bool(check["problems"]), bool(check["tips"])
        self.ready_part.visible = not check["problems"] and status != "ready"
        self.ready_note.visible = status == "ready"
        self.try_link.visible = bool(self.case["docs"] and self.case["questions"])
        steps = check["map"]
        self.map_part.visible = bool(steps)
        if steps:
            docs = [{"id": s["doc"], "title": s["title"], "src": s["src"]} for s in steps]
            links = {}
            for q in self.case["questions"]:
                for d in self.case["docs"]:
                    text = (d["title"] + " " + d["body"]).lower()
                    if any(a.lower() in text for a in q["accept"]):
                        links.setdefault(d["id"], []).append(q["id"])
            shown = evidence.board_state(docs, [{"id": q["id"], "text": q["text"] or "..."} for q in self.case["questions"]], {k["id"]: "B2" for k in docs}, links,
                                         threads=[[s["from"], s["doc"]] for s in steps], labels={k: v["label"] for k, v in self.sources.items()})
            for c in shown["claims"]:  # here a string means "the answer stands in this document", not how strong it is
                c["strength"], c["word"] = (0.9, "Can be answered") if c["by"] else (0.0, "No answer to find")
            for x in shown["strings"]:
                x["strength"] = 0.7
            self.stage.draw(shown)
            n["steps"].innerHTML = "".join("<li><b>%s</b> from %s, by searching \"%s\"</li>" % (os_kit.esc(s["title"]), os_kit.esc(s["from_title"]), os_kit.esc(s["key"])) for s in steps)

    def _save(self):
        data = self._data()
        r = state.call("studio_save", self.case_id, data)
        if r:
            self.case = anvil.server.call("studio_get", self.case_id)["case"]
            self._panel("docs", self.case["docs"])
            self._panel("questions", self.case["questions"])
            self._panel("gates", self.case["gates"])
            self._show(r["check"], r["status"])
        return r

    @handle("save_button", "click")
    def save_button_click(self, **event_args):
        r = self._save()
        if r:
            left = len(r["check"]["problems"])
            state.toast("Saved. %s to fix before a class can use it." % state.plural(left, "point") if left else "Saved. Nothing is missing.", "ok")
            anvil.js.get_dom_node(self.check_part).scrollIntoView({"behavior": "smooth", "block": "start"})

    @handle("ready_button", "click")
    def ready_button_click(self, **event_args):
        if not self.fiction_box.checked:
            state.toast("Please confirm that everything in this case is invented.", "error")
            return
        if self._save() and state.call("studio_ready", self.case_id, True):
            d = anvil.server.call("studio_get", self.case_id)
            self._show(d["check"], d["status"])
            state.toast("Ready. Set it from your class page.", "ok")

    @handle("delete_button", "click")
    def delete_button_click(self, **event_args):
        if confirm("This can't be undone.", title="Delete this case?", buttons=[("Cancel", False), ("Delete", True)], role="app-dialog") and state.call("studio_delete", self.case_id):
            state.toast("Deleted.", "ok")
            router.go("studio")
