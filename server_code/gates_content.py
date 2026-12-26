"""The law and ethics gate: one real decision before a method is used in a case (Cases.py asks it, on the server).

GATES[case id] = list of gates. A gate with `src` stands in front of that terminal source: the first search there waits
for the decision. A gate without `src` is a shortcut somebody offers; it never blocks the case, but using it has a price.
    allowed / fair / wide   the three questions, answered with facts (is it allowed here? fair to this person? proportionate?)
    options: (id, text, effect, cost, result)
        effect "open"   the method is used within limits
               "taint"  it is used too widely: the documents in `taint` can no longer support an answer or a report
               "closed" the source stays shut; the learner may think again (nothing is lost)
    why     HQ's reasoning, shown after the decision      law   keys of LAW, shown before and after
Results and reasons leave the server only after a choice. General information, not legal advice: the page says so.
"""

LAW = {  # every source opened or read in an official index on 2026-12-26
    "collect": ("Québec: a business needs a serious and legitimate interest set out before it collects personal information, takes only what is necessary, and normally collects it from the person.",
                "Commission d'accès à l'information", "https://www.cai.gouv.qc.ca/protection-renseignements-personnels/information-entreprises-privees/collecte-renseignements-personnels_entreprises"),
    "public": ("United Kingdom: personal data taken from public sources still needs a lawful basis.",
               "Information Commissioner's Office", "https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/individual-rights/the-right-to-be-informed/what-common-issues-might-come-up-in-practice/"),
    "balance": ("European Union: relying on a legitimate interest takes three tests: the interest, the need, and the balance with the person's rights.",
                "European Data Protection Board, Guidelines 1/2024", "https://www.edpb.europa.eu/system/files/2024-10/edpb_guidelines_202401_legitimateinterest_en.pdf"),
    "harass": ("Canada: repeatedly following, contacting or watching someone so that they reasonably fear for their safety can be criminal harassment.",
               "Criminal Code, section 264", "https://laws-lois.justice.gc.ca/eng/acts/C-46/section-264.html"),
    "access": ("Canada: getting into a computer or an account without authorisation is an offence, and so is identity fraud.",
               "RCMP, cybercrime and the Criminal Code (in French)", "https://grc.ca/fr/cyberchoix/cybercriminalite-et-code-criminel"),
    "licence": ("Québec: looking for people or information for a client is private security work that needs a licence. Media and scientific research are among the exceptions.",
                "Private Security Act, as passed (in French)", "https://www.publicationsduquebec.gouv.qc.ca/fileadmin/Fichiers_client/lois_et_reglements/LoisAnnuelles/fr/2006/2006C23F.PDF"),
    "prive": ("Québec : une entreprise doit avoir un intérêt sérieux et légitime, fixé avant la collecte, et ne prendre que les renseignements nécessaires, en principe auprès de la personne elle-même.",
              "Commission d'accès à l'information", "https://www.cai.gouv.qc.ca/protection-renseignements-personnels/information-entreprises-privees/collecte-renseignements-personnels_entreprises"),
    "harcele": ("Canada : suivre, contacter ou surveiller quelqu'un de façon répétée au point de lui faire raisonnablement craindre pour sa sécurité peut constituer du harcèlement criminel.",
                "Code criminel, article 264", "https://laws-lois.justice.gc.ca/fra/lois/C-46/section-264.html"),
    "acces": ("Canada : accéder à un ordinateur ou à un compte sans autorisation est une infraction, tout comme la fraude à l'identité.",
              "GRC, cybercriminalité et Code criminel", "https://grc.ca/fr/cyberchoix/cybercriminalite-et-code-criminel"),
    "image": ("Québec : le droit à l'image fait partie du droit à la vie privée. Publier la photo d'une personne reconnaissable demande en général son accord.",
              "Éducaloi", "https://educaloi.qc.ca/capsules/le-droit-a-limage/"),
    "media": ("Québec : la loi sur les renseignements personnels dans le secteur privé ne vise pas le matériel journalistique, historique ou généalogique recueilli pour informer légitimement le public.",
              "Commission d'accès à l'information", "https://www.cai.gouv.qc.ca/protection-renseignements-personnels/information-entreprises-privees/champ-application-loi_entreprises"),
}


def _g(gid, src, title, ask, allowed, fair, wide, options, why, law, taint=()):
    return {"id": gid, "src": src, "title": title, "ask": ask, "facts": [allowed, fair, wide],
            "options": [{"id": o[0], "text": o[1], "effect": o[2], "cost": o[3], "result": o[4]} for o in options],
            "why": why, "law": list(law), "taint": list(taint)}


GATES: dict = {
    "c1": [
        _g("home", "image", "A photo can hold somebody's home", "The photo was taken indoors, in the finder's kitchen. The image lab reads everything, including where it was taken.",
           "Joe posted it in public himself.", "He wanted to help a cat, not publish his address.", "Mrs Okafor needs to reach him. She doesn't need his house number.",
           [("all", "Read it and put the full address in the note to the client", "taint", 10, "Mrs Okafor's nephew turns up on Birch Lane at eleven at night. Joe hands the cat over and deletes his account. The photo can no longer support your findings."),
            ("limit", "Read it, report the street only, and let her message him on the board", "open", 0, "She writes, he answers in ten minutes, and he offers to bring the cat round."),
            ("no", "Leave the photo alone", "closed", 0, "Careful, but too careful: a public photo about a found cat is a fair thing to read. What you pass on is the question. Decide again.")],
           "Being able to see something is not the same as needing to pass it on. Read what the question needs, report less than you know, and leave the contact to the person who was offered it.", ["public", "collect"], ["c1i1"]),
        _g("fake", "", "A shortcut: a fake owner", "A friend offers to message Joe as \"the real owner\" from a new account, to see what he says.",
           "Pretending to be someone else can be fraud.", "Joe would be deceived for being kind.", "The board post already answers the question.",
           [("do", "Let the friend send it", "taint", 15, "Joe now has two owners and trusts neither. He asks for a chip number and stops replying for two days."),
            ("dont", "Say no", "open", 0, "Nothing was lost: his first post already says how to reach him.")],
           "Observe, don't touch. A pretext costs trust that nobody can give back.", ["access"], []),
    ],
    "c2": [
        _g("face", "image", "Whose face is it?", "A reverse search will match a face against pictures from all over the web.",
           "Dana sent you the photo she was given.", "If the picture is stolen, its owner is a victim too.", "You need to know if the photo belongs to the captain. You don't need the other man's life.",
           [("limit", "Search this one photo and stop when its source is clear", "open", 0, "You find the real man, who is already warning people about it."),
            ("wide", "Search the photo, then collect the other man's family and friends too", "taint", 10, "You now hold a file about a trainer in Valencia who did nothing. It has to be deleted, and the lawyer asks why it was ever made."),
            ("no", "Refuse, faces are off limits", "closed", 0, "Fair instinct for strangers in the street. Here the photo was sent to your client as proof of identity. Decide again.")],
           "The person in a stolen photo is a second victim. Establish that it's stolen, then leave him in peace.", ["public", "balance"], ["c2s1"]),
        _g("bait", "", "A shortcut: bait the scammer", "Dana's brother wants to log in as Dana and lure the captain into sending his location.",
           "Using her account without her knowing is not allowed.", "She would find out that her family spoke in her name.", "The payment email already links him to other reports.",
           [("do", "Help him write the messages", "taint", 15, "The captain notices the new tone, deletes the profile and moves on to someone else. The trail Dana could have reported is gone."),
            ("dont", "Say no, and ask Dana what she wants to do", "open", 0, "Dana reports the profile herself, with the evidence still online.")],
           "It's her account and her decision. Evidence for a report is worth more than a trap.", ["access"], []),
    ],
    "c3": [
        _g("trace", "records", "From a shop to a person", "The register names the directors of a company, with their other companies.",
           "Company registers are public on purpose.", "A director's role is public. Her family isn't part of it.", "Priya wants something for the police and the bank.",
           [("wide", "Look up the director, her relatives and where they live", "taint", 10, "The bank's lawyer strikes your whole register section: half of it is about people who never ran a shop."),
            ("limit", "Look up the company and the director's role in it, nothing private", "open", 0, "Two pages, all of it usable."),
            ("no", "Stay out of the register", "closed", 0, "A company register exists so that people can check who they pay. Decide again.")],
           "Follow the role, not the person.", ["balance", "public"], ["c3r1"]),
    ],
    "c4": [
        _g("follow", "social", "Reading a claimant's posts", "Grant's profile is public. His insurer wants to know what he did after 3 October.",
           "Public posts may be read. In Québec, doing this for a client takes an investigator's licence.", "He may really be hurt. Two photos don't make a diagnosis.", "The claim covers a few weeks, not ten years.",
           [("friend", "Send a friend request to see the private posts as well", "taint", 15, "He accepts, then finds out who you are. His lawyer calls it deception and the insurer drops your report."),
            ("limit", "Read public posts from the weeks of the claim, without an account", "open", 0, "Everything you use can be shown to a judge, with its date."),
            ("no", "Don't look at him at all", "closed", 0, "An insurer may check a claim, if it stays with what the claim needs. Decide again.")],
           "Stay with what is public and with the weeks in question. The moment you ask to be let in, you are no longer observing.", ["licence", "collect"], ["c4s2", "c4s3"]),
    ],
    "c5": [
        _g("debt", "records", "Finding somebody who moved", "A law firm holds a judgment and wants a city and an employer.",
           "There is a court file. In Québec, tracing people for a client takes a licence.", "He owes money. He is still entitled to live without visitors.", "The firm needs a place to serve papers, not a daily routine.",
           [("limit", "Search for the city and the employer, for the court process only", "open", 0, "The firm files for a garnishment. Nobody rings his doorbell."),
            ("wide", "Also note his home, his car and when he is out", "taint", 10, "The firm refuses the file: nobody asked for a surveillance report, and keeping it is a risk to them."),
            ("no", "Refuse, tracing people is stalking", "closed", 0, "It can be, which is why you ask for the judgment number first. You have it. Decide again.")],
           "Purpose decides. The same search for a jealous ex would be a no.", ["licence", "harass"], ["c5r2"]),
    ],
    "c6": [
        _g("adult", "social", "Looking for an adult", "Leah is nineteen. The police have a file; the family asked for help.",
           "The search runs through the police coordinator.", "She may have chosen to leave.", "The coordinator needs a lead, not her friends' lives.",
           [("friends", "Write to her friends, they will know", "taint", 15, "One friend posts your message. By evening three strangers are guessing where she is, in public."),
            ("limit", "Read public posts and give the lead to the coordinator only", "open", 0, "The coordinator calls the residency's local police for a welfare check."),
            ("no", "She's an adult, stop here", "closed", 0, "A police file is open and the lead goes to them, not to the family. That makes it fair to look. Decide again.")],
           "A lead goes to the people who can check on her without exposing her.", ["harass", "public"], ["c6s2"]),
    ],
    "c7": [
        _g("crowd", "social", "Thirty-seven accounts", "Behind the photo is a crowd of new accounts. Some may belong to real people.",
           "Reading public posts to check a claim is ordinary newsroom work.", "A real reader who shared in fear is not a conspirator.", "The editor asked whether the photo is real, not who to blame.",
           [("name", "List all 37 accounts in the article", "taint", 10, "Two of them are pensioners from Ridge Avenue. The paper prints a correction before lunch."),
            ("limit", "Describe the pattern, name only the account that posted the photo", "open", 0, "The story holds, and nobody is chased over it."),
            ("no", "Don't look at accounts", "closed", 0, "Then you can't say who posted first. Decide again.")],
           "Report the behaviour of the network. Naming ordinary people turns readers against them.", ["public", "balance"], ["c7s3"]),
    ],
    "c8": [
        _g("crew", "", "A shortcut: ring the captain", "The broker offers the captain's private number so you can \"just ask him\".",
           "Your client told you not to contact the crew.", "The captain could lose his job, or worse.", "The register already lists the owners.",
           [("dont", "Say no and keep to the records", "open", 0, "The register gives the answer in writing."),
            ("do", "Call and say you're from the port", "taint", 15, "The owner hears about it within the hour, and the paperwork changes overnight.")],
           "Contact tips people off and puts someone between you and the owner.", ["access"], []),
    ],
}


def gates_for(case):
    """A case's gates: its own list (new cases carry one), or the ones above for the first eight."""
    return case.get("gates") if case.get("gates") is not None else GATES.get(case["id"], [])


def public_law(keys):
    return [{"text": LAW[k][0], "label": LAW[k][1], "url": LAW[k][2]} for k in keys if k in LAW]
