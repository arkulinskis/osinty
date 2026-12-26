from anvil import *
import anvil.js
import anvil.server
from anvil.js import window

from ._anvil_designer import ClassConsoleTemplate
from ... import evidence, lifetime, os_kit, router, state

EVENTS = {"search": "Searched", "pin": "Pinned", "gate": "Decided", "string": "Tied to", "hint": "Took a hint for", "wrong": "Wrong answer", "right": "Right answer",
          "theory": "First idea", "conclusion": "Conclusion", "report": "Wrote the answer", "solved": "Closed the case, score", "restart": "Started again", "check": "Checked",
          "filed": "Filed", "claimed": "Brought a training run along"}
REFRESH_MS = 20000


class ClassConsole(ClassConsoleTemplate):
    """#class/<id>: the instructor's console, students by tasks, refreshed every 20 seconds while it is open.
    #class/<id>/<task>/<student>: one student's work on one task: the evidence board, decisions, trail and report, with
    four marks on the reasoning. Server: Classroom.py (class_console, assign_task, class_work, mark_work, class_csv...)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.class_id = args[0] if args else ""
        self._timer = None
        self._library: list = []
        self.d: dict = {}
        self.work: dict = {}
        self.deep = len(args) > 2
        ok = self._open_work(*list(args)[1:3]) if self.deep else self._load()
        self.missing.visible = not ok
        self.console_part.visible = ok and not self.deep
        self.work_part.visible = ok and self.deep
        if ok and not self.deep:
            self.dom_nodes["grid"].onclick = anvil.js.report_exceptions(self._grid_click)
            self._timer = window.setInterval(anvil.js.report_exceptions(self._refresh), REFRESH_MS)

    def leave(self):
        if self._timer is not None:
            window.clearInterval(self._timer)
            self._timer = None

    # ------------------------------------------------------------------ the console
    def _load(self):
        d = anvil.server.call("class_console", self.class_id)
        if not d.get("ok"):
            return False
        self._library = anvil.server.call("class_library")["items"]
        self.case_box.items = [("%s: %s" % (c["group"], c["title"]), c["id"]) for c in self._library]
        state.set_control_attr(self.note_box, "maxlength", 300)
        self._draw(d)
        return True

    def _refresh(self):
        if window.document.hidden:
            return
        d = state.call_quiet("class_console", self.class_id)
        if d and d.get("ok"):
            self._draw(d)

    def _draw(self, d):
        self.d, n, c = d, self.dom_nodes, d["class"]
        router.set_title(c["name"])
        n["name"].textContent, n["code"].textContent = c["name"], c["code"]
        is_open = c["status"] == "open"
        self.open_button.text = "Close joining" if is_open else "Open joining"
        n["code_note"].textContent = "Students join with this code." if is_open else "Joining is closed. Nobody new can come in."
        n["updated"].textContent = "Updated at " + str(window.Date().toLocaleTimeString([], {"hour": "2-digit", "minute": "2-digit"}))
        full = not d["limits"]["open"] and len(d["students"]) >= d["limits"]["students"]
        self.full_note.visible = full
        tasks, students = d["tasks"], d["students"]
        self.empty.visible = not (tasks and students)
        n["empty_text"].textContent = ("Set the first task above, then give your students the code." if not tasks and not students else
                                       "Nobody has joined yet. Give your students the code." if not students else "Set the first task above.")
        esc = os_kit.esc
        head = "<th scope='col'>Student</th>" + "".join(
            "<th scope='col'><span>%s</span>%s<button type='button' class='osn-textlink' data-remove-task='%s' aria-label='Remove the task %s'>Remove</button></th>"
            % (esc(t["title"]), ("<small>due %s</small>" % state.short_date(t["due"])) if t["due"] else "", t["code"], esc(t["title"])) for t in tasks)
        rows = []
        for m in students:
            cells = "".join("<td>%s</td>" % self._cell(t, m) for t in tasks)
            rows.append("<tr><th scope='row'>%s<button type='button' class='osn-textlink' data-remove-student='%s' aria-label='Remove %s from the class'>Remove</button></th>%s</tr>"
                        % (esc(m["name"]), esc(m["id"]), esc(m["name"]), cells))
        n["grid"].innerHTML = "<table class='osn-grid'><thead><tr>%s</tr></thead><tbody>%s</tbody></table>" % (head, "".join(rows))

    def _cell(self, t, m):
        c = m["cells"][t["code"]]
        if c["status"] == "new":
            return "<span class='muted'>Not started</span>"
        text = ("%d" % c["score"]) if c["status"] == "done" else ("%d of %d" % (c["answered"], t["questions"]) if t["questions"] else "Working")
        extra = "marks shown" if c["released"] else "marked" if c["marked"] else "to mark" if c["status"] == "done" else "last seen " + state.ago(c["last"])
        return "<a class='osn-cell osn-%s' href='%s'><b>%s</b><small>%s</small></a>" % (c["status"], router.href("class", self.class_id, t["code"], m["id"]), text, extra)

    def _grid_click(self, event):
        b = event.target.closest("button")
        if not b:
            return
        task, student = b.getAttribute("data-remove-task"), b.getAttribute("data-remove-student")
        if task and confirm("The task goes, with everybody's work on it and its marks. This can't be undone.", title="Remove this task?",
                            buttons=[("Cancel", False), ("Remove", True)], role="app-dialog") and state.call("remove_task", task):
            self._refresh()
        elif student and confirm("Their name, their work for this class and its marks are deleted. This can't be undone.", title="Remove this student?",
                                 buttons=[("Cancel", False), ("Remove", True)], role="app-dialog") and state.call("remove_student", self.class_id, student):
            self._refresh()

    @handle("assign_button", "click")
    def assign_button_click(self, **event_args):
        due = self.due_box.date
        r = anvil.server.call("assign_task", self.class_id, self.case_box.selected_value, self.note_box.text or "", str(due)[:10] if due else "")
        if r.get("ok"):
            self.note_box.text, self.due_box.date = "", None
            state.toast("Set for the class.", "ok")
            self._refresh()
        elif r.get("upgrade"):
            lifetime.offer("Setting your own cases")
        else:
            state.toast(r["error"], "error")

    @handle("copy_button", "click")
    def copy_button_click(self, **event_args):
        link = str(window.location.href).split("#")[0] + router.href("class", "join", self.d["class"]["code"])
        os_kit.copy(link, "Invitation link copied.")

    @handle("open_button", "click")
    def open_button_click(self, **event_args):
        if state.call("update_class", self.class_id, {"status": "closed" if self.d["class"]["status"] == "open" else "open"}):
            self._refresh()

    @handle("code_button", "click")
    def code_button_click(self, **event_args):
        if confirm("The old code stops working. Students who already joined stay.", title="Make a new code?",
                   buttons=[("Cancel", False), ("New code", True)], role="app-dialog") and state.call("update_class", self.class_id, {"new_code": True}):
            self._refresh()

    @handle("csv_button", "click")
    def csv_button_click(self, **event_args):
        r = state.call("class_csv", self.class_id)
        if r:
            a = os_kit.make("a")
            a.href = "data:text/csv;charset=utf-8," + window.encodeURIComponent("\ufeff" + r["csv"])
            a.download = r["name"] + ".csv"
            a.click()

    @handle("delete_button", "click")
    def delete_button_click(self, **event_args):
        if confirm("All names, all work and all marks of this class are deleted. This can't be undone.", title="Delete this class?",
                   buttons=[("Cancel", False), ("Delete the class", True)], role="app-dialog") and state.call("delete_class", self.class_id):
            state.toast("The class is gone.", "ok")
            router.go("class")

    def licence_click(self, event):
        lifetime.offer("Bigger classes")

    # ------------------------------------------------------------------ one student's work
    def _open_work(self, code, member):
        r = anvil.server.call("class_work", code, member)
        if not r.get("ok"):
            return False
        self.work, n, esc = r, self.dom_nodes, os_kit.esc
        state.set_attr(self.back_link, "href", router.href("class", self.class_id))
        n["w_title"].textContent = "%s: %s" % (r["student"], r["task"]["title"])
        cell = r["cell"]
        n["w_state"].textContent = ("Finished, %d of 100" % cell["score"]) if cell["status"] == "done" else "In progress" if cell["status"] == "open" else "Not started"
        news = r["kind"] == "news"
        self.case_part.visible = not news
        titles = r.get("titles") or {}
        n["trail"].innerHTML = "".join(
            "<li><time>%s</time><span><b>%s</b> %s%s</span></li>" % (esc(self._clock(e["t"])), esc(EVENTS.get(e["k"], e["k"])), esc(self._what(e["x"])),
                                                                  (" <em>%s</em>" % esc("; ".join(titles.get(x, x) for x in e["d"]))) if e["d"] else "")
            for e in r["trail"]) or "<li>Nothing yet.</li>"
        if news:
            f = r["filed"].get("filed")
            n["decisions"].innerHTML = "" if not f else (
                "<p><b>%s.</b> %s</p>" % (esc(f["decision_text"]), "After the deadline." if f["late"] else "In time.") +
                "<ul>" + "".join("<li>%s %s: %s</li>" % ("Ticked" if x["ticked"] else "Left open", esc(x["text"]), esc(x["why"])) for x in f["lines"]) + "</ul>")
        else:
            st = r["state"]
            b = st["board"]
            docs = [d for d in st["found"] if d.get("pinned") or b["links"].get(d["id"])]
            claims = [{"id": q["id"], "text": q["answer"] or q["text"]} for q in st["questions"]]
            shown = evidence.board_state(docs, claims, b["grades"], b["links"], st["tainted"], st["pivots"], {"web": "Web", "social": "Social", "records": "Records", "whois": "WHOIS",
                                                                                                          "archive": "Archive", "image": "Image lab"})
            self.w_board.visible = bool(docs)
            self.no_board.visible = not docs
            if docs:
                self.stage.draw(shown)
                self.claims_panel.items = shown["claims"]
            parts = []
            for g in st["gates"]:
                pick = next((o["text"] for o in g["options"] if o["id"] == g["choice"]), None)
                parts.append("<li><b>%s</b> %s</li>" % (esc(g["title"]), esc(pick) if pick else "<span class='muted'>Not decided.</span>"))
            th = st.get("theory")
            if th and th.get("first"):
                names = {o["id"]: o["text"] for o in th["options"]}
                parts.append("<li><b>First idea:</b> %s%s</li>" % (esc(names[th["first"]]), (" <b>Conclusion:</b> %s, %d%% sure" % (esc(names[th["final"]]), th["sure"])) if th.get("final") else ""))
            n["decisions"].innerHTML = "<ul>%s</ul>" % "".join(parts) if parts else "<p class='muted'>This case asks for no decision.</p>"
            rep = st["report"]
            num = {d["id"]: i + 1 for i, d in enumerate(st["found"])}
            if rep.get("answer") or rep.get("statements"):
                n["report"].innerHTML = ("<p class='osn-quote'>%s</p><ul>%s</ul>" % (esc(rep.get("answer") or "No answer line."), "".join(
                    "<li>%s <b>%s</b>%s%s</li>" % (esc(x["text"]), "Assessment" if x["kind"] == "assessment" else "Fact", (", %s confidence" % x["conf"]) if x["conf"] else "",
                                                 " " + esc(", ".join(titles.get(d, d) for d in x["docs"])) if x["docs"] else ", no source") for x in rep["statements"])) +
                    ("<p><b>Not known:</b> %s</p>" % esc(rep["unknown"]) if rep.get("unknown") else "") + ("<p><b>Other explanation:</b> %s</p>" % esc(rep["other"]) if rep.get("other") else ""))
            else:
                n["report"].innerHTML = "<p class='muted'>No report yet.</p>"
        m = r["marks"] or {}
        given = m.get("marks") or {}
        for i, box in enumerate((self.m0, self.m1, self.m2, self.m3)):
            crit = r["criteria"][i]
            (n["c0"], n["c1"], n["c2"], n["c3"])[i].textContent = crit["text"]
            box.items = [("Not marked", None), ("0 · missing", 0), ("1 · weak", 1), ("2 · fair", 2), ("3 · good", 3), ("4 · excellent", 4)]
            box.selected_value = given.get(crit["id"])
        self.comment_box.text = str(m.get("comment") or "")
        state.set_control_attr(self.comment_box, "maxlength", 1500)
        self._mark_state(bool(m.get("released")))
        return True

    def _what(self, text):
        """"q2" in the trail reads as "question 2"."""
        return "question " + text[1:] if text[:1] == "q" and text[1:].isdigit() else text

    def _clock(self, iso):
        return str(anvil.js.new(window.Date, iso).toLocaleString([], {"day": "numeric", "month": "short", "hour": "2-digit", "minute": "2-digit"}))

    def _mark_state(self, released):
        self.dom_nodes["m_state"].textContent = "The student sees these marks." if released else "Only you see this until you show it."

    def _save(self, release):
        r, marks = self.work, {}
        for crit, box in zip(r["criteria"], (self.m0, self.m1, self.m2, self.m3)):
            if box.selected_value is not None:
                marks[crit["id"]] = box.selected_value
        out = state.call("mark_work", r["task"]["code"], r["member"], marks, self.comment_box.text or "", release)
        if out:
            self._mark_state(out["marks"]["released"])
            state.toast("Shown to the student." if release else "Saved. Only you see it.", "ok")

    @handle("draft_button", "click")
    def draft_button_click(self, **event_args):
        self._save(False)

    @handle("release_button", "click")
    def release_button_click(self, **event_args):
        self._save(True)
