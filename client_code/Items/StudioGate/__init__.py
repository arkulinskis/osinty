from anvil import *

from ._anvil_designer import StudioGateTemplate
from ... import state


class StudioGate(StudioGateTemplate):
    """One law and ethics decision of a case being written. item = {gate, n, sources, law, docs (titles), host}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        g = self.item["gate"]
        self.dom_nodes["n"].textContent = "Decision %d" % self.item["n"]
        self.src_box.items = [("Nowhere: it's an offer to refuse", "")] + [("Before the first search in: " + v["label"], k) for k, v in self.item["sources"].items()]
        self.src_box.selected_value = g.get("src") or ""
        self.title_box.text, self.ask_box.text, self.why_box.text = g.get("title", ""), g.get("ask", ""), g.get("why", "")
        facts = list(g.get("facts") or []) + ["", "", ""]
        self.f0.text, self.f1.text, self.f2.text = facts[0], facts[1], facts[2]
        options = list(g.get("options") or [])
        defaults = ["open", "taint", "closed"]
        for i, (t, e, r) in enumerate(self._rows()):
            o = options[i] if i < len(options) else {}
            e.items = [("Within limits", "open"), ("Too wide", "taint"), ("Too careful, think again", "closed")]
            t.text, e.selected_value, r.text = o.get("text", ""), o.get("effect") or defaults[i], o.get("result", "")
        self.taint_box.text = ", ".join(str(x)[1:] for x in g.get("taint") or [])
        self.law_box.items = [("No legal note", "")] + [(x["text"][:90], x["id"]) for x in self.item["law"]]
        self.law_box.selected_value = (g.get("law") or [""])[0]
        state.set_control_attr(self.taint_box, "inputmode", "numeric")

    def _rows(self):
        return [(self.t0, self.e0, self.r0), (self.t1, self.e1, self.r1), (self.t2, self.e2, self.r2)]

    def data(self):
        return {"src": self.src_box.selected_value, "title": self.title_box.text or "", "ask": self.ask_box.text or "", "why": self.why_box.text or "",
                "facts": [self.f0.text or "", self.f1.text or "", self.f2.text or ""], "law": [self.law_box.selected_value] if self.law_box.selected_value else [],
                "taint": ["d" + x.strip() for x in (self.taint_box.text or "").split(",") if x.strip().isdigit()],
                "options": [{"text": t.text, "effect": e.selected_value, "result": r.text or ""} for t, e, r in self._rows() if t.text]}

    @handle("remove_button", "click")
    def remove_button_click(self, **event_args):
        self.item["host"].drop("gates", self)
