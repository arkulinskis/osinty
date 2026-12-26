from anvil import *

from ._anvil_designer import StudioDocTemplate
from ... import state


class StudioDoc(StudioDocTemplate):
    """One document of a case being written. item = {doc, n, sources, host}; data() reads it back."""

    def __init__(self, **properties):
        super().__init__(**properties)
        d = self.item["doc"]
        self.dom_nodes["n"].textContent = "Document %d" % self.item["n"]
        self.src_box.items = [(v["label"], k) for k, v in self.item["sources"].items()]
        self.src_box.selected_value = d.get("src") or "web"
        self.title_box.text, self.date_box.text, self.url_box.text, self.body_box.text = d.get("title", ""), d.get("date", ""), d.get("url", ""), d.get("body", "")
        self.keys_box.text = ", ".join(d.get("keys") or [])
        state.set_control_attr(self.body_box, "maxlength", 1500)

    def data(self):
        return {"src": self.src_box.selected_value, "title": self.title_box.text or "", "date": self.date_box.text or "", "url": self.url_box.text or "",
                "body": self.body_box.text or "", "keys": [k.strip() for k in (self.keys_box.text or "").split(",") if k.strip()]}

    @handle("remove_button", "click")
    def remove_button_click(self, **event_args):
        self.item["host"].drop("docs", self)
