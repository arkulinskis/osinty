from anvil import *
import anvil.js
from anvil.js import window

from ._anvil_designer import WeighRowTemplate
from ... import evidence, french, state


class WeighRow(WeighRowTemplate):
    """Weigh one pinned document: how far you trust the source (A to F), how likely the content is (1 to 6), and which
    questions it helps to answer. item = {doc, grade, links, questions [{id, n, text}], off, label, lang, host}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i, n = self.item, self.dom_nodes
        lang = i["lang"]
        n["title"].textContent = i["doc"]["title"]
        n["src"].textContent = i["label"]
        self.off_note.visible = i["off"]
        self.tools.visible = not i["off"]
        self.letter.items = [(french.tr(lang, "Source not graded"), "")] + [(t, k) for k, t in evidence.SOURCE_SCALE[lang]]
        self.number.items = [(french.tr(lang, "Claim not graded"), "")] + [(t, k) for k, t in evidence.CLAIM_SCALE[lang]]
        g = i["grade"]
        self.letter.selected_value = g[0] if g else ""
        self.number.selected_value = g[1] if g else ""
        state.set_control_attr(self.letter, "aria-label", ("Fiabilité de la source : " if lang == "fr" else "Reliability of the source: ") + i["doc"]["title"])
        state.set_control_attr(self.number, "aria-label", ("Crédibilité du contenu : " if lang == "fr" else "Credibility of the content: ") + i["doc"]["title"])
        for q in i["questions"]:
            b = window.document.createElement("button")
            b.type, b.className, b.textContent = "button", "osn-chip" + (" on" if q["id"] in i["links"] else ""), "Q%d" % q["n"] if q["id"] != "trap" else "?"
            b.title = q["text"]
            b.setAttribute("aria-pressed", "true" if q["id"] in i["links"] else "false")
            b.setAttribute("aria-label", ("Soutient : " if lang == "fr" else "Supports: ") + q["text"])
            b.onclick = anvil.js.report_exceptions(lambda e, qid=q["id"], el=b: self._toggle(qid, el))
            n["chips"].appendChild(b)
        if lang == "fr":
            french.apply(self)

    def _toggle(self, qid, el):
        on = el.getAttribute("aria-pressed") != "true"
        el.setAttribute("aria-pressed", "true" if on else "false")
        el.className = "osn-chip" + (" on" if on else "")
        self.item["host"].tie(self.item["doc"]["id"], qid, on)

    def _graded(self):
        a, b = self.letter.selected_value, self.number.selected_value
        self.item["host"].weigh(self.item["doc"]["id"], (a + b) if a and b else "")

    @handle("letter", "change")
    def letter_change(self, **event_args):
        self._graded()

    @handle("number", "change")
    def number_change(self, **event_args):
        self._graded()
