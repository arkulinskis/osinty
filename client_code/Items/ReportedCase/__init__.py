from anvil import *

from ._anvil_designer import ReportedCaseTemplate
from ... import os_kit, state


class ReportedCase(ReportedCaseTemplate):
    """Admin: a case an instructor wrote, its reports and its text. item = a row of admin_class_cases + host."""

    def __init__(self, **properties):
        super().__init__(**properties)
        c, n = self.item, self.dom_nodes
        n["title"].textContent = c["title"]
        n["meta"].textContent = "%s, by %s, saved %s" % ({"draft": "Draft", "ready": "In use", "removed": "Taken down"}[c["status"]], c["author"], state.ago(c["updated"]))
        n["reports"].innerHTML = "".join("<li><b>%s</b> %s <span class='muted'>%s</span></li>" % (os_kit.esc(r["reason"]), os_kit.esc(r["details"]), state.ago(r["when"])) for r in c["reports"])
        n["text"].innerHTML = os_kit.paras(c["text"].split("\n\n"))
        self.keep_button.visible = bool(c["reports"])
        self.toggle_button.text = "Put it back" if c["status"] == "removed" else "Take it down"

    def _do(self, action):
        if state.call("admin_class_case", self.item["id"], action):
            self.item["host"].reload_cases()

    @handle("keep_button", "click")
    def keep_button_click(self, **event_args):
        self._do("keep")

    @handle("toggle_button", "click")
    def toggle_button_click(self, **event_args):
        self._do("restore" if self.item["status"] == "removed" else "remove")
