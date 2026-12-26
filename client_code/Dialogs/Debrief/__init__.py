from anvil import *

from ._anvil_designer import DebriefTemplate
from ... import french, os_kit


class Debrief(DebriefTemplate):
    """HQ's debrief after a case is closed (and from "Read the debrief"). Closes with "next" to go to the cabinet.
    guest_xp (a guest's training run of case #1): the XP waiting for them; the main button becomes "Join the Bureau"
    and closes with "join"."""

    def __init__(self, title="", debrief=None, result=None, guest_xp=None, lang="en", no_xp=False, **properties):
        super().__init__(**properties)
        n = self.dom_nodes
        n["title"].textContent = title
        guest = guest_xp is not None
        self.score_line.visible = bool(result)
        if result:
            n["score"].textContent = ("Résultat : %s/100" if lang == "fr" else "Score %s/100") % result["score"]
            if guest:
                n["xp"].textContent = " · entraînement, non enregistré" if lang == "fr" else " · training run, not saved"
            elif no_xp:
                n["xp"].textContent = " · no XP here"
            else:
                n["xp"].textContent = (" · +%s XP" % result["xp_gained"]) if result.get("xp_gained") else " · replay, no new XP"
        n["body"].innerHTML = os_kit.paras(debrief or [])
        self.join_box.visible = guest
        self.stay_button.text, self.next_button.text = french.tr(lang, "Stay here"), french.tr(lang, "Next case")
        if lang == "fr":
            french.apply(self)
        if guest:
            n["join_text"].textContent = (("Créez un compte gratuit pour garder vos %s XP et ouvrir les autres dossiers." if lang == "fr" else
                                           "Join the Bureau to bank +%s XP. Sign up now and this run is saved to your record, "
                                           "with the rest of the case files waiting.") % guest_xp)
            self.next_button.text = french.tr(lang, "Join the Bureau")
            self.next_button.role = ["btn", "btn-primary", "ic-arrow"]

    @handle("stay_button", "click")
    def stay_button_click(self, **event_args):
        self.raise_event("x-close-alert", value=None)

    @handle("next_button", "click")
    def next_button_click(self, **event_args):
        self.raise_event("x-close-alert", value="join" if self.join_box.visible else "next")
