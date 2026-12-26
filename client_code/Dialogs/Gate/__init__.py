from anvil import *
import anvil.js
from anvil.js import window

from ._anvil_designer import GateTemplate
from ... import french, os_kit


class Gate(GateTemplate):
    """The decision before a method: is it allowed here, is it fair to this person, is it proportionate? Facts and official
    sources first, then the choice; what happens next is told after it. decide(option id) is the page's server call and
    returns the gate as it now stands (or None). Closes with "go" when the way is open."""

    def __init__(self, gate=None, lang="en", decide=None, **properties):
        super().__init__(**properties)
        self._gate, self._lang, self._decide = gate, lang, decide
        if lang == "fr":
            french.apply(self)
            self.close_button.text = "Fermer"
        self._draw()

    def _draw(self):
        g, n, fr = self._gate, self.dom_nodes, self._lang == "fr"
        n["title"].textContent = g["title"]
        n["ask"].textContent = g["ask"]
        for key, text in zip(("f1", "f2", "f3"), g["facts"]):
            n[key].textContent = text
        n["law"].innerHTML = "".join('<li>%s <a href="%s" target="_blank" rel="noopener">%s</a></li>' % (os_kit.esc(x["text"]), os_kit.esc(x["url"]), os_kit.esc(x["label"]))
                                     for x in g["law"])
        self.law_part.visible = bool(g["law"])
        n["options"].innerHTML = ""
        for o in g["options"]:
            b = window.document.createElement("button")
            b.type, b.className, b.textContent = "button", "osn-option" + (" on" if o["id"] == g["choice"] else ""), o["text"]
            b.disabled = bool(g["done"])
            b.onclick = anvil.js.report_exceptions(lambda e, oid=o["id"]: self._pick(oid))
            n["options"].appendChild(b)
        self.result.visible = bool(g["choice"])
        if g["choice"]:
            n["what"].textContent = g["result"]
            n["why"].textContent = g.get("why") or ""
            n["cost"].textContent = ("" if not g.get("cost") else ("Ce choix coûte %d points." if fr else "This choice costs %d points.") % g["cost"])
            self.result.classes["bad"] = g["effect"] == "taint"
        self.close_button.visible = bool(g["done"])

    def _pick(self, oid):
        new = self._decide(oid)
        if new:
            self._gate = new
            self._draw()
            anvil.js.get_dom_node(self.result).scrollIntoView({"behavior": "smooth", "block": "nearest"})

    @handle("close_button", "click")
    def close_button_click(self, **event_args):
        self.raise_event("x-close-alert", value="go")
