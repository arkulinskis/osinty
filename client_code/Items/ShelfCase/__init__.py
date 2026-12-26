from anvil import *

from ._anvil_designer import ShelfCaseTemplate
from ... import os_kit, router, state


class ShelfCase(ShelfCaseTemplate):
    """A case on the shelves beside the cabinet (bias traps, season, French). item = a card from list_cases; a season case
    before its month has only a month and a level."""

    def __init__(self, **properties):
        super().__init__(**properties)
        c, n = self.item, self.dom_nodes
        month = state.month_year(c["month"]) if c.get("month") else ""
        if c.get("locked"):
            n["title"].textContent = month
            n["teaser"].textContent = "Opens on 1 %s." % month
            n["meta"].textContent = "%s, about %d minutes" % (c["level"], c["minutes"])
            self.link.classes["off"] = True
            state.set_attr(self.link, "href", None)
            return
        n["title"].textContent = c["title"]
        n["teaser"].textContent = c["teaser"]
        bits = [month] if month else []
        bits += [c["level"], "%d minutes" % c["minutes"]]
        if c["solved"]:
            bits.append("closed, %s of 100" % c["best"])
        elif c["status"] != "new":
            bits.append("open on your desk")
        elif c.get("over"):
            bits.append("way through published, now practice")
        elif c.get("month"):
            bits.append("%s XP, way through on %s" % (c["xp"], os_kit.long_date(c["solution_from"])))
        else:
            bits.append("%s XP" % c["xp"])
        n["meta"].textContent = ", ".join(bits)
        state.set_attr(self.link, "href", router.href("cases", c["id"]))
