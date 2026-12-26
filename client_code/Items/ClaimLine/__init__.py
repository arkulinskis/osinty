from anvil import *

from ._anvil_designer import ClaimLineTemplate
from ... import evidence, french


class ClaimLine(ClaimLineTemplate):
    """One conclusion in words, beside the board: how well it stands and what holds it up. item = a claim from
    evidence.board_state() + lang."""

    def __init__(self, **properties):
        super().__init__(**properties)
        c, n, lang = self.item, self.dom_nodes, self.item.get("lang", "en")
        n["word"].textContent = c["word"]
        n["word"].className = "osn-word osn-w%d" % evidence.level(c["strength"])
        n["text"].textContent = c["n"] + ". " + c["text"]
        n["by"].textContent = (french.tr(lang, "Held up by: ") + "; ".join("%s (%s)" % (b["title"], b["grade"] or french.tr(lang, "not graded")) for b in c["by"])
                               if c["by"] else french.tr(lang, "No documents hold it up yet."))
