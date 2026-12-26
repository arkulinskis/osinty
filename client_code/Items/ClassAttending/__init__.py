from anvil import *

from ._anvil_designer import ClassAttendingTemplate
from ... import state


class ClassAttending(ClassAttendingTemplate):
    """A class I'm a student in, with its tasks. item = an entry of my_classes()["attending"] + criteria + host."""

    def __init__(self, **properties):
        super().__init__(**properties)
        c, n = self.item, self.dom_nodes
        n["name"].textContent = c["name"]
        n["who"].textContent = "Instructor: %s. The class sees you as \"%s\"." % (c["teacher"], c["as"])
        self.tasks_panel.items = [dict(t, criteria=c["criteria"]) for t in c["tasks"]]
        self.no_tasks.visible = not c["tasks"]

    @handle("leave_button", "click")
    def leave_button_click(self, **event_args):
        if confirm("Your name, your work for this class and its marks are deleted. Your own cases stay.", title="Leave this class?",
                   buttons=[("Cancel", False), ("Leave", True)], role="app-dialog") and state.call("leave_class", self.item["id"]):
            state.toast("You left the class.", "ok")
            self.item["host"].reload()
