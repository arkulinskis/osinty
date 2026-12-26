"""The French side of the case desk: strings the Python code writes, for cases with lang "fr" (page texts carry data-fr).

    french.tr(lang, "Pin as evidence")   the French text, or the English one unchanged
    french.apply(component)              every element inside with data-fr gets that text
"""
import anvil.js

from . import os_kit

FR = {
    "Pin as evidence": "Épingler au tableau", "Unpin": "Retirer", "new": "nouveau", "pinned": "épinglé", "Run": "Chercher", "Submit": "Répondre",
    "Your answer": "Votre réponse", "Hint (%d left)": "Indices restants : %d", "Restart": "Recommencer", "Read the debrief": "Lire le bilan",
    "Best score": "Meilleur résultat", "Score if you crack it now": "Résultat si vous terminez maintenant", "Training score": "Résultat d'entraînement",
    "Ready. Pick a source, type a query, press Run.": "Prêt. Choisissez une source, écrivez une recherche, puis Chercher.",
    "no results. Try other keywords, a different source, or something you found earlier.": "aucun résultat. Essayez d'autres mots, une autre source, ou un indice déjà trouvé.",
    "Copied into the search box. Pick a source and Run.": "Copié dans la recherche. Choisissez une source, puis Chercher.",
    "Pinned to your board.": "Épinglé à votre tableau.", "Unpinned.": "Retiré du tableau.", "Correct. Keep digging.": "Exact. Continuez.",
    "That doesn't match the evidence. -4 points.": "Ça ne colle pas aux preuves. -4 points.", "Take a hint?": "Prendre un indice?",
    "It costs 8 points off this case's score.": "Il coûte 8 points sur ce dossier.", "Cancel": "Annuler", "Show the hint": "Voir l'indice",
    "Restart this case?": "Recommencer ce dossier?", "Your notebook, board, answers and decisions are cleared.": "Votre carnet, votre tableau, vos réponses et vos décisions seront effacés.",
    " Your XP and best score stay.": " Vos XP et votre meilleur résultat restent.",
    "Decide": "Décider", "Read again": "Relire", "Think again": "Y repenser", "Decision needed before the first search here": "Décision à prendre avant la première recherche",
    "An offer you may refuse": "Une offre que vous pouvez refuser", "Within limits": "Dans les limites", "Too wide": "Trop loin", "Left alone for now": "Laissé de côté pour l'instant",
    "No documents hold it up yet.": "Aucun document ne la soutient encore.", "Held up by: ": "Soutenue par : ", "not graded": "sans cote",
    "Report saved.": "Rapport enregistré.", "Copied.": "Copié.", "Fact": "Fait", "Assessment": "Appréciation", "No confidence stated": "Certitude non précisée",
    "Low confidence": "Certitude faible", "Moderate confidence": "Certitude moyenne", "High confidence": "Certitude élevée", "Next case": "Autres dossiers", "Stay here": "Rester ici",
    "Join the Bureau": "Créer un compte", "Save the report": "Enregistrer le rapport", "Copy as text": "Copier le texte", "Print or save as PDF": "Imprimer ou enregistrer en PDF",
    "Add a line": "Ajouter une ligne", "Source not graded": "Source sans cote", "Claim not graded": "Contenu sans cote",
}


def tr(lang, text):
    return FR.get(text, text) if lang == "fr" else text


def apply(component):
    root = anvil.js.get_dom_node(component)
    for el in os_kit.nodes(root, "[data-fr]"):
        el.textContent = el.getAttribute("data-fr")
