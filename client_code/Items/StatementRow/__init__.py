from anvil import *
import anvil.js
from anvil.js import window

from ._anvil_designer import StatementRowTemplate
from ... import evidence, french, state


class StatementRow(StatementRowTemplate):
    """One line of a report: fact or assessment, its sources by number, how sure you are. item = {line, sources [{id, n,
    label, src, grade}], lang, host}. data() reads it back; the warning compares the claim with what the evidence carries."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i, s = self.item, self.item["line"]
        lang = self.lang = i["lang"]
        fr = lang == "fr"
        self.docs = list(s["docs"])
        self.text_box.text = s["text"]
        self.text_box.placeholder = "Une phrase, un fait ou un jugement" if fr else "One sentence, one fact or one judgement"
        self.kind.items = [(french.tr(lang, "Fact"), "fact"), (french.tr(lang, "Assessment"), "assessment")]
        self.kind.selected_value = s["kind"]
        self.conf.items = [(french.tr(lang, t), k) for t, k in (("No confidence stated", ""), ("Low confidence", "low"), ("Moderate confidence", "moderate"), ("High confidence", "high"))]
        self.conf.selected_value = s["conf"]
        for c, label in ((self.text_box, "Texte de la ligne" if fr else "Text of this line"), (self.kind, "Fait ou appréciation" if fr else "Fact or assessment"),
                         (self.conf, "Certitude" if fr else "Confidence"), (self.remove_button, "Retirer la ligne" if fr else "Remove this line")):
            state.set_control_attr(c, "aria-label", label)
        for d in i["sources"]:
            b = window.document.createElement("button")
            b.type, b.textContent, b.title = "button", "[%d]" % d["n"], d["label"]
            b.className = "osn-chip" + (" on" if d["id"] in self.docs else "")
            b.setAttribute("aria-pressed", "true" if d["id"] in self.docs else "false")
            b.setAttribute("aria-label", "Source %d: %s" % (d["n"], d["label"]))
            b.onclick = anvil.js.report_exceptions(lambda e, did=d["id"], el=b: self._cite(did, el))
            self.dom_nodes["cites"].appendChild(b)
        self._advise()

    def _cite(self, did, el):
        on = did not in self.docs
        self.docs = self.docs + [did] if on else [x for x in self.docs if x != did]
        el.className = "osn-chip" + (" on" if on else "")
        el.setAttribute("aria-pressed", "true" if on else "false")
        self._advise()
        self.item["host"].changed()

    def data(self):
        return {"text": self.text_box.text or "", "kind": self.kind.selected_value, "docs": self.docs, "conf": self.conf.selected_value}

    def _advise(self):
        fr, s = self.lang == "fr", evidence.strength([(d["src"], d["grade"]) for d in self.item["sources"] if d["id"] in self.docs])
        best, said, warn = evidence.confidence(s), self.conf.selected_value, ""
        order = ["low", "moderate", "high"]
        if not self.docs:
            warn = "Aucune source : le lecteur doit vous croire sur parole." if fr else "No source: the reader has to take your word for it."
        elif said and order.index(said) > order.index(best):
            warn = (("Vos sources portent au plus une certitude %s." % {"low": "faible", "moderate": "moyenne", "high": "élevée"}[best]) if fr
                    else "Your sources carry %s confidence at most." % best)
        elif self.kind.selected_value == "assessment" and not said:
            warn = (("Une appréciation dit à quel point vous êtes sûr. Vos sources portent : %s." % {"low": "faible", "moderate": "moyenne", "high": "élevée"}[best]) if fr
                    else "An assessment says how sure you are. Your sources carry: %s." % best)
        self.dom_nodes["warn"].textContent = warn

    @handle("kind", "change")
    def kind_change(self, **event_args):
        self._advise()
        self.item["host"].changed()

    @handle("conf", "change")
    def conf_change(self, **event_args):
        self._advise()
        self.item["host"].changed()

    @handle("text_box", "change")
    def text_box_change(self, **event_args):
        self.item["host"].changed()

    @handle("remove_button", "click")
    def remove_button_click(self, **event_args):
        self.item["host"].drop(self)
