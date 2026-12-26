from anvil import *

from ._anvil_designer import TaskLineTemplate
from ... import os_kit, router, state

NAMES = {"new": "Not started", "open": "In progress", "done": "Finished"}


class TaskLine(TaskLineTemplate):
    """A student's task: what, by when, how far, and the marks once the instructor shows them. item = a task from
    my_classes() + criteria."""

    def __init__(self, **properties):
        super().__init__(**properties)
        t, n = self.item, self.dom_nodes
        cell = t["cell"]
        n["title"].textContent = t["title"]
        bits = [NAMES[cell["status"]]]
        if cell["status"] == "done":
            bits[0] += ", %s of 100" % cell["score"]
        if t["due"]:
            bits.append("due " + os_kit.long_date(t["due"]))
        n["meta"].textContent = " · ".join(bits)
        n["note"].textContent = t["note"]
        n["note"].style.display = "" if t["note"] else "none"
        state.set_attr(self.open_link, "href", router.href("newsroom" if t["news"] else "cases", t["case"]))
        n["go"].textContent = {"new": "Start", "open": "Go on", "done": "Look again"}[cell["status"]]
        m = t.get("marks")
        self.marks_part.visible = bool(m)
        if m:
            n["marks"].innerHTML = "".join("<li><b>%s/4</b> %s</li>" % (m["marks"].get(c["id"], 0), os_kit.esc(c["text"])) for c in t["criteria"])
            n["comment"].textContent = m["comment"]
