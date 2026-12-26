"""How much a conclusion can carry, worked out from the Admiralty grades and the number of independent sources.

    evidence.strength([(source, "B2"), ...])   0..1: the best piece counts most, a second kind of source adds a lot,
                                               more of the same source adds little, an ungraded piece hardly counts
    evidence.word(s, lang)                     Solid / Fair / Thin / Nothing holds it up
    evidence.confidence(s)                     the most a report should claim: "high", "moderate", "low"
    evidence.board_state(...)                  the state Components/BoardStage draws
A rule of thumb for learning, not a scientific measure: the page says so.
"""
LETTERS = {"A": 1.0, "B": 0.8, "C": 0.6, "D": 0.4, "E": 0.15, "F": 0.3}
NUMBERS = {"1": 1.0, "2": 0.8, "3": 0.6, "4": 0.4, "5": 0.1, "6": 0.3}
WORDS = {"en": ("Solid", "Fair", "Thin", "Nothing holds it up"), "fr": ("Solide", "Correct", "Mince", "Rien ne la soutient")}
SOURCE_SCALE = {"en": [("A", "A · completely reliable"), ("B", "B · usually reliable"), ("C", "C · fairly reliable"), ("D", "D · not usually reliable"),
                       ("E", "E · unreliable"), ("F", "F · can't be judged")],
                "fr": [("A", "A · tout à fait fiable"), ("B", "B · habituellement fiable"), ("C", "C · assez fiable"), ("D", "D · peu fiable"),
                       ("E", "E · pas fiable"), ("F", "F · impossible à juger")]}
CLAIM_SCALE = {"en": [("1", "1 · confirmed elsewhere"), ("2", "2 · probably true"), ("3", "3 · possibly true"), ("4", "4 · doubtful"), ("5", "5 · improbable"),
                      ("6", "6 · can't be judged")],
               "fr": [("1", "1 · confirmé ailleurs"), ("2", "2 · probablement vrai"), ("3", "3 · peut-être vrai"), ("4", "4 · douteux"), ("5", "5 · improbable"),
                      ("6", "6 · impossible à juger")]}


def weight(grade):
    if not grade or len(grade) < 2:
        return 0.28
    a, b = LETTERS.get(grade[0], 0.3), NUMBERS.get(grade[1], 0.3)
    return 0.6 * min(a, b) + 0.4 * (a + b) / 2


def strength(items):
    if not items:
        return 0.0
    ranked = sorted([(weight(g), src) for src, g in items], reverse=True)
    best, best_src = ranked[0]
    out = best * 0.72
    independent = [w for w, src in ranked[1:] if src != best_src]
    if independent:
        out += 0.35 * independent[0]
    out += 0.06 * sum(w for w, src in ranked[1:] if src == best_src)
    return max(0.0, min(1.0, out))


def level(s):
    return 0 if s >= 0.75 else 1 if s >= 0.5 else 2 if s > 0 else 3


def word(s, lang="en"):
    return WORDS[lang if lang in WORDS else "en"][level(s)]


def confidence(s):
    return ("high", "moderate", "low", "low")[level(s)]


def board_state(docs, claims, grades, links, off=(), threads=(), labels=None, lang="en", focus=None):
    """docs [{id, src, title}], claims [{id, text}] in order. off = documents that can't be used."""
    labels = labels or {}
    cards = [{"id": d["id"], "title": d["title"], "sub": labels.get(d["src"], d["src"]), "src": d["src"], "grade": grades.get(d["id"], ""),
              "off": d["id"] in off} for d in docs]
    on = [d for d in docs if d["id"] not in off]
    out, strings = [], []
    for i, c in enumerate(claims):
        held = [d for d in on if c["id"] in (links.get(d["id"]) or [])]
        s = strength([(d["src"], grades.get(d["id"], "")) for d in held])
        out.append({"id": c["id"], "n": str(i + 1), "text": c["text"], "strength": round(s, 3), "word": word(s, lang),
                    "by": [{"title": d["title"], "grade": grades.get(d["id"], ""), "src": labels.get(d["src"], d["src"])} for d in held]})
        for d in held:
            strings.append({"from": d["id"], "to": c["id"], "strength": round(min(s, weight(grades.get(d["id"], ""))), 3)})
    ids = [d["id"] for d in docs]
    return {"cards": cards, "claims": out, "strings": strings, "threads": [list(t) for t in threads if t[0] in ids and t[1] in ids],
            "focus": focus, "offWord": "INUTILISABLE" if lang == "fr" else "UNUSABLE"}
