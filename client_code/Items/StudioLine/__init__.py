from anvil import *

from ._anvil_designer import StudioLineTemplate
from ... import router, state


class StudioLine(StudioLineTemplate):
    """One of my own cases. item = {id, title, status, updated}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        c, n = self.item, self.dom_nodes
        n["title"].textContent = c["title"]
        n["meta"].textContent = {"draft": "Draft", "ready": "Ready to set as class work"}[c["status"]] + ", saved " + state.ago(c["updated"])
        state.set_attr(self.link, "href", router.href("studio", c["id"]))
