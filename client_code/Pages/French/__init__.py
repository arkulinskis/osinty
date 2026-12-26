from anvil import *
import anvil.server

from ._anvil_designer import FrenchTemplate
from ... import os_kit, router, state


class French(FrenchTemplate):
    """#fr : la trousse de départ en français. Trois dossiers, trois leçons de droit et leur questionnaire. La page dit ce
    qui est en français et ce qui ne l'est pas encore. Ouverte sans compte (le premier dossier aussi).
    Serveur : Quick.py (french_pack), Cases.py pour les dossiers."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        d, n, esc = anvil.server.call("french_pack"), self.dom_nodes, os_kit.esc
        me = state.me()
        n["cases"].innerHTML = "".join(
            "<a class='osn-row-link' href='%s'><span><b>%s</b><span class='muted'>%s</span><span class='small muted'>%s, %d minutes%s</span></span><i class='ic ic-arrow'></i></a>"
            % (router.href("cases", c["id"]), esc(c["title"]), esc(c["teaser"]), esc(c["level"]), c["minutes"], ". Sans compte." if c["id"] == "f1" else "" if me else ". Compte gratuit.") for c in d["cases"])
        law = d["law"]
        n["law_title"].textContent, n["law_intro"].textContent = law["title"], law["intro"]
        n["lessons"].innerHTML = "".join(
            "<details class='osn-fold'%s><summary><h3>%d. %s</h3></summary>%s%s</details>"
            % (" open" if i == 0 else "", i + 1, esc(x["title"]), os_kit.paras(x["body"]),
               "<ul class='osn-lawlist'>%s</ul>" % "".join("<li>%s <a href='%s' target='_blank' rel='noopener'>%s</a></li>" % (esc(l["text"]), esc(l["url"]), esc(l["label"])) for l in x["law"]) if x["law"] else "")
            for i, x in enumerate(law["lessons"]))
        n["links"].innerHTML = "".join("<li><a href='%s' target='_blank' rel='noopener'>%s</a></li>" % (esc(u), esc(t)) for t, u in law["links"])
        n["checked"].textContent = law["checked"]
        self.quiz.open("droit")
