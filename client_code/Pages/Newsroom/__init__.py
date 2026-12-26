from anvil import *
import anvil.js
import anvil.server

from ._anvil_designer import NewsroomTemplate
from ... import os_kit, router, state


class Newsroom(NewsroomTemplate):
    """#newsroom: the verification desk, three invented viral claims. #newsroom/<id> (or <id>@TASK for class work): one
    story under a deadline. Every check costs minutes; then tick what you can stand up and publish, correct or hold.
    Open to guests. Server: News.py (news_list, news_open, news_check, news_file), which knows the truth and says it
    only for checks that were made."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.claim_id = args[0] if args else ""
        self.done: list = []
        self.ticks: list = []
        self.story: dict = {}
        self.list_part.visible = not self.claim_id
        self.play_part.visible = self.missing.visible = False
        if not self.claim_id:
            self._list()
            return
        r = anvil.server.call("news_open", self.claim_id, [])
        self.missing.visible = not r.get("ok")
        self.play_part.visible = bool(r.get("ok"))
        if r.get("ok"):
            self.dom_nodes["checks"].onclick = anvil.js.report_exceptions(self._check_click)
            self.dom_nodes["statements"].onchange = anvil.js.report_exceptions(self._tick)
            self.dom_nodes["decisions"].onclick = anvil.js.report_exceptions(self._file_click)
            self.task_note.visible = "@" in self.claim_id
            self._draw(r["story"])
            self._result(r.get("filed"))

    def _list(self):
        esc = os_kit.esc
        rows = []
        for c in anvil.server.call("news_list")["claims"]:
            rows.append("<a class='osn-row-link' href='%s'><span><b>%s</b><span class='muted'>%s</span><span class='small muted'>%s, %d minutes to the deadline%s</span></span><i class='ic ic-arrow'></i></a>"
                        % (router.href("newsroom", c["id"]), esc(c["title"]), esc(c["claim"]), esc(c["place"]), c["deadline"], (", your best %d of 100" % c["best"]) if c["best"] is not None else ""))
        self.dom_nodes["claims"].innerHTML = "".join(rows)

    def _draw(self, s):
        self.story, n, esc = s, self.dom_nodes, os_kit.esc
        self.done = [c["id"] for c in s["checks"] if c["text"] is not None]
        router.set_title(s["title"])
        n["title"].textContent, n["place"].textContent, n["claim"].textContent = s["title"], s["place"], s["claim"]
        late = s["used"] > s["deadline"]
        n["clock"].textContent = ("%d minutes over the deadline" % (s["used"] - s["deadline"])) if late else "%d minutes left until %s" % (s["left"], s["bulletin"])
        n["clock_bar"].style.width = "%d%%" % min(100, 100 * s["used"] / s["deadline"])
        n["clock_box"].className = "osn-clock" + (" late" if late or s["left"] <= 4 else "")
        n["pressure"].innerHTML = "".join("<p>%s</p>" % esc(p) for p in s["pressure"])
        n["checks"].innerHTML = "".join(
            ("<li class='done'><b>%s</b><span class='small muted'>%d min</span><p>%s</p>%s</li>" % (esc(c["label"]), c["minutes"], esc(c["text"]), ("<p class='osn-warn'>%s</p>" % esc(c["unfair"])) if c["unfair"] else ""))
            if c["text"] is not None else
            "<li><button type='button' class='osn-checkbtn' data-check='%s'><span>%s</span><span class='small'>%d min</span></button></li>" % (c["id"], esc(c["label"]), c["minutes"]) for c in s["checks"])
        n["statements"].innerHTML = "".join("<label class='osn-tick'><input type='checkbox' value='%s'%s><span>%s</span></label>" % (x["id"], " checked" if x["id"] in self.ticks else "", esc(x["text"])) for x in s["statements"])
        n["decisions"].innerHTML = "".join("<button type='button' class='osn-option' data-decision='%s'>%s</button>" % (d["id"], esc(d["text"])) for d in s["decisions"])

    def _check_click(self, event):
        b = event.target.closest("[data-check]")
        if not b:
            return
        r = state.call("news_check", self.claim_id, self.done, b.getAttribute("data-check"))
        if r:
            self._draw(r["story"])

    def _tick(self, event):
        v = str(event.target.value)
        self.ticks = [x for x in self.ticks if x != v] + ([v] if event.target.checked else [])

    def _file_click(self, event):
        b = event.target.closest("[data-decision]")
        if not b:
            return
        r = state.call("news_file", self.claim_id, self.done, self.ticks, b.getAttribute("data-decision"))
        if r:
            self._result(r["result"])
            os_kit.celebrate(r)
            anvil.js.get_dom_node(self.result_part).scrollIntoView({"behavior": "smooth", "block": "start"})

    def _result(self, f):
        self.result_part.visible = bool(f)
        self.work_part.visible = not f
        if not f:
            return
        n, esc = self.dom_nodes, os_kit.esc
        n["r_score"].textContent = "%d of 100" % f["score"]
        n["r_after"].textContent = f["after"]
        n["r_verdict"].textContent = ("The right call, but nothing you checked supports it. Next time that luck runs out." if f["lucky"] else
                                      "That was the right call." if f["decision"] == f["right"] else "A stronger choice: %s." % f["right_text"].lower())
        n["r_late"].textContent = "You filed after the deadline: %d minutes of checks." % f["used"] if f["late"] else "Filed in time, after %d minutes of checks." % f["used"]
        n["r_lines"].innerHTML = "".join("<li class='%s'><b>%s</b> %s %s</li>" % ("good" if x["right"] else "bad", esc(x["text"]), "You ticked it." if x["ticked"] else "You left it open.", esc(x["why"])) for x in f["lines"])
        n["r_unfair"].textContent = " ".join(f["unfair"])
        n["r_lesson"].textContent = f["lesson"]
        self.again_button.visible = "@" not in self.claim_id
        self.back_link.visible = "@" in self.claim_id

    @handle("again_button", "click")
    def again_button_click(self, **event_args):
        router.go("newsroom", self.claim_id)

    @handle("list_button", "click")
    def list_button_click(self, **event_args):
        router.go("newsroom")
