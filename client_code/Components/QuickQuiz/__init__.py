from anvil import *
import anvil.server

from ._anvil_designer import QuickQuizTemplate
from ... import os_kit, state


class QuickQuiz(QuickQuizTemplate):
    """A short quiz checked by the server (Quick.py). open("protect") loads it; the answers come only after handing in."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self._id, self._fr = "", False

    def open(self, quiz_id):
        r = anvil.server.call("quick_quiz", quiz_id)
        self._id, self._fr = quiz_id, r["lang"] == "fr"
        self.quiz_panel.items = [{"i": i, "q": q["q"], "options": q["options"], "lang": r["lang"]} for i, q in enumerate(r["questions"])]
        self.hand_button.text = "Corriger" if self._fr else "Check my answers"
        self.hand_button.visible = True
        self.result.visible = False

    @handle("hand_button", "click")
    def hand_button_click(self, **event_args):
        qs = self.quiz_panel.get_components()
        picks = [getattr(q, "answer")() for q in qs]
        if -1 in picks:
            state.toast("Répondez d'abord à toutes les questions." if self._fr else "Answer every question first.", "error")
            return
        r = state.call("quick_submit", self._id, picks)
        if not r:
            return
        for q, m in zip(qs, r["marks"]):
            getattr(q, "show_result")({"correct": m["right"], "answer": m["answer"], "why": m["why"]})
        self.result.visible = True
        self.dom_nodes["score"].textContent = ("%d bonnes réponses sur %d." if self._fr else "%d of %d right.") % (r["score"], r["total"])
        self.hand_button.visible = False
        os_kit.celebrate(r)
