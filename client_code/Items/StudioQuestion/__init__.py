from anvil import *

from ._anvil_designer import StudioQuestionTemplate


class StudioQuestion(StudioQuestionTemplate):
    """One question of a case being written. item = {q, n, host}; data() reads it back."""

    def __init__(self, **properties):
        super().__init__(**properties)
        q = self.item["q"]
        hints = list(q.get("hints") or []) + ["", ""]
        self.dom_nodes["n"].textContent = "Question %d" % self.item["n"]
        self.text_box.text, self.accept_box.text = q.get("text", ""), ", ".join(q.get("accept") or [])
        self.h1_box.text, self.h2_box.text = hints[0], hints[1]

    def data(self):
        return {"text": self.text_box.text or "", "accept": [a.strip() for a in (self.accept_box.text or "").split(",") if a.strip()],
                "hints": [h for h in (self.h1_box.text, self.h2_box.text) if h]}

    @handle("remove_button", "click")
    def remove_button_click(self, **event_args):
        self.item["host"].drop("questions", self)
