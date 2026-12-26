from anvil import *

from ._anvil_designer import GateLineTemplate
from ... import french


class GateLine(GateLineTemplate):
    """One law and ethics decision of a case: what it is about, and what you decided. item = a gate from the case state
    + label (the source it guards) + lang + host."""

    def __init__(self, **properties):
        super().__init__(**properties)
        g, n, lang = self.item, self.dom_nodes, self.item["lang"]
        n["title"].textContent = g["title"]
        if g["choice"]:
            text = {"open": "Within limits", "taint": "Too wide", "closed": "Left alone for now"}[g["effect"]]
            n["state"].className = "osn-word osn-w%d" % {"open": 0, "taint": 2, "closed": 1}[g["effect"]]
        else:
            text = "Decision needed before the first search here" if g["src"] else "An offer you may refuse"
            n["state"].className = "small muted"
        n["state"].textContent = french.tr(lang, text) + ((" · " + g["label"]) if g["src"] and not g["choice"] else "")
        self.open_button.text = french.tr(lang, "Read again" if g["done"] else "Think again" if g["choice"] else "Decide")

    @handle("open_button", "click")
    def open_button_click(self, **event_args):
        self.item["host"].open_gate(self.item["id"])
