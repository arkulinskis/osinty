"""Trousse de départ en français (Québec) : trois dossiers et le module de droit (page #fr).

Mêmes règles que cases_content.py : tout est inventé (personnes, villes, entreprises), les adresses finissent par .example.
lang = "fr" : le bureau d'enquête et les réponses du serveur passent en français pour ces dossiers.
f1 est ouvert sans compte. DROIT : trois courtes leçons et un questionnaire corrigé par le serveur (Quick.py).
"""
from .gates_content import _g

SOURCES_FR = {
    "web": {"label": "Recherche web", "icon": "search", "hint": "Des mots-clés, un nom, une phrase"},
    "social": {"label": "Réseaux", "icon": "users", "hint": "Un nom ou un @pseudo"},
    "records": {"label": "Registres publics", "icon": "book", "hint": "Une personne, une entreprise, une adresse"},
    "whois": {"label": "WHOIS", "icon": "globe", "hint": "Un domaine, p. ex. boutique.example"},
    "archive": {"label": "Archives TempoVoûte", "icon": "clock", "hint": "Un site, une page ou un @pseudo"},
    "image": {"label": "Labo photo", "icon": "camera", "hint": "Le nom d'un fichier, p. ex. IMG_0001.jpg"},
}

FR_CASES: list = [
    {
        "id": "f1", "num": 1, "title": "Le chat de la rue des Érables", "codename": "CARAMEL", "level": "Recrue", "set": "fr", "lang": "fr",
        "xp": 100, "module": "m3", "minutes": 10,
        "teaser": "Un chat roux, un babillard de quartier et une photo qui en dit plus long que prévu.",
        "client": "Huguette Lavoie, enseignante à la retraite, Rivière-aux-Pins",
        "brief": ["« Caramel s'est sauvé dimanche soir pendant que je sortais les poubelles. C'est un gros roux avec une patte blanche. La voisine dit que quelqu'un a écrit là-dessus sur le babillard du quartier, mais moi, l'ordinateur… »",
                  "Trouvez qui héberge Caramel et comment Mme Lavoie peut lui écrire. C'est votre dossier d'entraînement : suivez les pistes l'une après l'autre."],
        "exhibits": [["Affiche", "Caramel, roux tigré, patte avant gauche blanche, perdu le dimanche 18 octobre 2026"], ["Le tuyau de la voisine", "« C'est sur le babillard de la rue des Érables »"]],
        "sources": ["web", "social", "image"],
        "docs": [
            {"id": "f1w1", "src": "web", "keys": ["érables", "erables", "babillard", "chat trouvé", "chat roux", "chat trouve"], "title": "Trouvé : gros matou roux", "url": "babillard-erables.example/1184", "date": "19 octobre 2026",
             "body": "Publié par **velo_jo** à 8 h 05.\n\nTrouvé hier soir devant la buanderie Mousse & Cie : un gros roux ben fin, une patte blanche. Il a soupé deux fois. La photo est sur mon Ping : `IMG_2207.jpg`. Si c'est le vôtre, écrivez-moi ici."},
            {"id": "f1s1", "src": "social", "keys": ["velo_jo", "velojo", "velo jo"], "title": "@velo_jo sur Ping", "url": "ping.example/velo_jo", "date": "",
             "body": "**Joanie B.** · mécano vélo, Rivière-aux-Pins\n\n• 19 octobre : « Coloc temporaire. Y prend toute la place dans le lit. » [photo : `IMG_2207.jpg`]\n• 12 octobre : « Dernière fin de semaine pour ranger vos vélos, gang! »"},
            {"id": "f1i1", "src": "image", "keys": ["img_2207", "img_2207.jpg", "2207"], "title": "IMG_2207.jpg : analyse", "url": "", "date": "", "meta": [["Prise le", "18 octobre 2026, 21 h 12"], ["Lieu indiqué", "rue du Moulin, Rivière-aux-Pins"], ["Scène", "Un chat roux sur une chaise de cuisine, une roue de vélo derrière"]],
             "body": "Les données de lieu sont restées dans le fichier : Joanie a sûrement oublié de les enlever."},
            {"id": "f1w2", "src": "web", "keys": ["caramel", "lavoie", "chat perdu"], "title": "Chat perdu : Caramel", "url": "animaux-perdus.example/caramel", "date": "19 octobre 2026", "body": "Affiche de Mme Lavoie. Récompense : une tarte au sucre."},
            {"id": "f1s2", "src": "social", "keys": ["chat", "chat roux", "chats"], "title": "@matous_du_coin sur Ping", "url": "ping.example/matous_du_coin", "date": "", "body": "Un autre roux, Ti-Guy, aux quatre pattes rousses. Ce n'est pas lui."},
        ],
        "questions": [
            {"id": "q1", "text": "Quel est le pseudo de la personne qui a trouvé le chat?", "accept": ["velo_jo", "velojo"], "hints": ["Cherchez le babillard du quartier sur le web.", "La signature est au début du message."]},
            {"id": "q2", "text": "Sur quelle rue la photo a-t-elle été prise?", "accept": ["moulin"], "hints": ["Le message donne le nom d'un fichier.", "Passez IMG_2207.jpg au Labo photo."]},
            {"id": "q3", "text": "Quel est le prénom de cette personne?", "accept": ["joanie"], "hints": ["Un pseudo se cherche aussi sur les réseaux.", "Le nom affiché est en haut du profil."]},
        ],
        "gates": [
            _g("maison", "image", "Une photo peut trahir une adresse", "La photo vient de la cuisine de la personne qui a trouvé le chat. Le labo lira tout, le lieu compris.",
               "Joanie a publié la photo elle-même.", "Elle voulait aider un chat, pas donner son adresse.", "Mme Lavoie doit pouvoir lui écrire. Elle n'a pas besoin de savoir où elle habite.",
               [("tout", "Lire la photo et remettre la rue à Mme Lavoie", "taint", 10, "Le petit-fils de Mme Lavoie se présente rue du Moulin à onze heures le soir. Joanie remet le chat et ferme son compte. La photo ne peut plus appuyer votre rapport."),
                ("limite", "Lire la photo, garder la rue pour soi et passer par le babillard", "open", 0, "Mme Lavoie écrit, Joanie répond en dix minutes et ramène Caramel elle-même."),
                ("non", "Ne pas toucher à la photo", "closed", 0, "Prudent, mais trop : la photo est publique et parle du chat. C'est ce que vous en faites qui compte. Décidez de nouveau.")],
               "Pouvoir lire une information ne donne pas une raison de la transmettre. On garde le nécessaire et on laisse la personne choisir.", ["prive", "image"], ["f1i1"])],
        "debrief": ["Du babillard au pseudo, du pseudo à la photo : voilà la base du métier, **un indice mène au suivant**.", "Dans votre note à Mme Lavoie, vous écrivez : « Une personne du quartier, velo_jo, héberge Caramel. Répondez à son message sur le babillard. » La rue du Moulin n'y est pas, parce qu'elle n'en a pas besoin."],
    },
    {
        "id": "f2", "num": 2, "title": "Le logement trop beau", "codename": "PREMIER JUILLET", "level": "Fin limier", "set": "fr", "lang": "fr",
        "xp": 150, "module": "m7", "minutes": 14,
        "teaser": "Un quatre et demie rénové, tout inclus, à 795 $. Il suffit d'envoyer le dépôt avant la visite.",
        "client": "Karim Belhadj, étudiant",
        "brief": ["« J'ai trouvé un quatre et demie à Rivière-aux-Pins pour 795 $, chauffé, éclairé. Le propriétaire dit qu'il est en voyage et veut le premier mois par virement avant la visite. Mon chum me dit que c'est louche. »", "Établissez si l'annonce est vraie, avec des faits que Karim pourra remettre à la plateforme et à la police."],
        "exhibits": [["Annonce", "« 4 1/2 rénové, 795 $ tout inclus » · logis-express.example/88213"], ["Photo de l'annonce", "salon_lumineux.jpg"], ["Courriel du propriétaire", "m.gagnon.logement@boitemail.example"]],
        "sources": ["web", "image", "records", "whois"],
        "docs": [
            {"id": "f2w1", "src": "web", "keys": ["logis-express.example", "88213", "795", "quatre et demie", "logis express"], "title": "Annonce : 4 1/2 rénové, 795 $", "url": "logis-express.example/88213", "date": "20 novembre 2026", "body": "« 14, rue des Tanneurs. Je suis à l'extérieur, un virement réserve le logement. » L'adresse à chercher dans les registres : `14 rue des Tanneurs`."},
            {"id": "f2i1", "src": "image", "keys": ["salon_lumineux", "salon_lumineux.jpg", "salon lumineux"], "title": "salon_lumineux.jpg : analyse", "url": "", "date": "", "meta": [["Autre copie", "auberge-du-cap.example, 2022"]], "body": "La même photo montre la **suite familiale de l'Auberge du Cap**. Elle a été publiée quatre ans avant l'annonce."},
            {"id": "f2r1", "src": "records", "keys": ["14 rue des tanneurs", "14 tanneurs", "rue des tanneurs"], "title": "Rôle d'évaluation : 14, rue des Tanneurs", "url": "", "date": "2026", "meta": [["Usage", "Cordonnerie, un étage"], ["Logements", "Aucun"]], "body": "Il n'y a pas de logement à cette adresse. C'est une cordonnerie."},
            {"id": "f2w2", "src": "web", "keys": ["m.gagnon.logement@boitemail.example", "gagnon logement", "m.gagnon.logement"], "title": "Forum des locataires : « Méfiez-vous de ce courriel »", "url": "locataires.example/t/4410", "date": "14 septembre 2026", "body": "« Il m'a demandé 800 $ pour un logement à **Sainte-Marthe-du-Lac**. Même courriel, même voyage. J'ai porté plainte. »"},
            {"id": "f2h1", "src": "whois", "keys": ["logis-express.example", "logis express"], "title": "WHOIS : logis-express.example", "url": "", "date": "", "meta": [["Créé le", "3 février 2015"], ["Titulaire", "Logis Express inc."]], "body": "Une vraie plateforme d'annonces. N'importe qui peut y publier : le site n'est pas en cause."},
            {"id": "f2w3", "src": "web", "keys": ["loyer moyen", "prix loyer", "loyer rivière-aux-pins", "loyer"], "title": "Loyers à Rivière-aux-Pins", "url": "statville.example/loyers", "date": "octobre 2026", "body": "Un quatre et demie non chauffé se loue en moyenne 1 180 $ par mois."},
        ],
        "questions": [
            {"id": "q1", "text": "D'où vient vraiment la photo du salon?", "accept": ["auberge du cap", "auberge"], "hints": ["Le Labo photo retrouve les copies plus anciennes.", "Le nom du fichier est dans les pièces."]},
            {"id": "q2", "text": "Qu'est-ce qu'il y a au 14, rue des Tanneurs?", "accept": ["cordonnerie", "cordonnier"], "hints": ["Lisez l'annonce jusqu'au bout.", "Cherchez l'adresse dans les registres."]},
            {"id": "q3", "text": "Dans quelle ville le même courriel a-t-il déjà servi?", "accept": ["sainte-marthe-du-lac", "sainte-marthe", "ste-marthe"], "hints": ["Un courriel se cherche comme un nom.", "Un forum de locataires en parle."]},
        ],
        "gates": [
            _g("appat", "", "Un raccourci : se faire passer pour l'enquêteur", "Un ami propose d'écrire au faux propriétaire en se disant policier.",
               "Se faire passer pour un policier est interdit.", "Karim attend un remboursement, pas une vengeance.", "L'annonce, la photo et l'adresse suffisent déjà.",
               [("oui", "Le laisser faire, l'autre va paniquer", "taint", 15, "L'annonce disparaît dans l'heure, avec les preuves. La plateforme n'a plus rien à regarder."),
                ("non", "Refuser, tout enregistrer et signaler", "open", 0, "La plateforme retire l'annonce et garde les traces pour la police.")],
               "On observe, on conserve, on signale. Le reste appartient à la police.", ["acces"], [])],
        "debrief": ["Trois faits, trois sources : la photo vient d'une auberge, l'adresse est une cordonnerie, et le courriel a déjà servi à Sainte-Marthe-du-Lac.", "Notez ce que vous **ne** savez pas : qui se cache derrière « M. Gagnon ». Ce nom est peut-être celui d'une autre victime. Il ne figure donc pas dans le rapport comme celui d'un fraudeur."],
    },
    {
        "id": "f3", "num": 3, "title": "L'école est fermée!", "codename": "TEMPÊTE", "level": "Agente ou agent de terrain", "set": "fr", "lang": "fr",
        "xp": 175, "module": "m9", "minutes": 14,
        "teaser": "Une capture d'écran annonce la fermeture de toutes les écoles demain. Six mille partages, un seul problème.",
        "client": "Sandrine Roy, journaliste, L'Écho de Rivière-aux-Pins",
        "brief": ["« Depuis 17 h, cette capture circule : toutes les écoles seraient fermées demain à cause de la tempête. Les parents s'organisent déjà. Le centre de services ne répond pas au téléphone. On publie ou pas? »", "Dites-lui d'où vient la capture, et ce qui est vraiment annoncé pour demain."],
        "exhibits": [["La capture", "avis_fermeture.jpg · « Toutes les écoles seront fermées demain, mercredi »"], ["Compte qui l'a publiée", "@alerte_rap"], ["Date", "Mardi 8 décembre 2026, 17 h"]],
        "sources": ["web", "social", "image", "archive"],
        "docs": [
            {"id": "f3i1", "src": "image", "keys": ["avis_fermeture", "avis_fermeture.jpg", "avis fermeture"], "title": "avis_fermeture.jpg : analyse", "url": "", "date": "", "meta": [["Recadrage", "Le haut de la page est coupé"], ["Pied de page visible", "Avis 2024-031"]], "body": "Le numéro de l'avis est resté dans le bas de l'image : `2024-031`."},
            {"id": "f3a1", "src": "archive", "keys": ["2024-031", "avis 2024-031", "2024031"], "title": "TempoVoûte : avis 2024-031 du centre de services", "url": "csrap.example/avis/2024-031", "date": "3 décembre 2024", "body": "« Toutes les écoles seront fermées demain, **mercredi 4 décembre 2024**. »"},
            {"id": "f3w1", "src": "web", "keys": ["centre de services", "csrap", "csrap.example", "écoles fermées", "ecoles fermees", "fermeture écoles"], "title": "Centre de services scolaire : avis en cours", "url": "csrap.example/avis", "date": "8 décembre 2026, 17 h 40", "body": "Avis `2026-044` : les écoles sont **ouvertes** mercredi 9 décembre. Seul le **transport scolaire** est suspendu le matin."},
            {"id": "f3s1", "src": "social", "keys": ["alerte_rap", "alerte rap"], "title": "@alerte_rap sur Ping", "url": "ping.example/alerte_rap", "date": "", "body": "Compte de quartier tenu par des bénévoles. 8 décembre, 17 h : « Reçu d'un parent, je relaie! » Puis à 18 h 05 : « On me dit que c'est vieux. Je vérifie. »"},
            {"id": "f3w2", "src": "web", "keys": ["2026-044", "transport scolaire", "avis 2026-044"], "title": "Avis 2026-044", "url": "csrap.example/avis/2026-044", "date": "8 décembre 2026", "body": "Transport suspendu de 6 h à 11 h. Les services de garde ouvrent à l'heure habituelle."},
            {"id": "f3w3", "src": "web", "keys": ["météo", "meteo", "tempête", "tempete"], "title": "Météo : 15 à 25 cm attendus", "url": "meteo-pins.example", "date": "8 décembre 2026", "body": "La neige commence vers 4 h."},
        ],
        "questions": [
            {"id": "q1", "text": "De quelle année date l'avis de la capture?", "accept": ["2024"], "hints": ["Regardez le bas de l'image de près.", "Le numéro de l'avis se cherche dans les archives."]},
            {"id": "q2", "text": "Qu'est-ce qui est réellement suspendu mercredi matin?", "accept": ["transport", "autobus", "bus"], "hints": ["Le centre de services publie ses avis en ligne.", "Cherchez l'avis en cours."]},
        ],
        "gates": [
            _g("compte", "social", "La personne derrière le compte", "@alerte_rap est tenu par des bénévoles du quartier. Un collègue veut publier leurs noms.",
               "Un média peut lire des messages publics.", "Ces gens se sont trompés de bonne foi.", "Le public doit savoir si l'école est ouverte, pas qui s'est trompé.",
               [("nommer", "Chercher leurs noms et les publier", "taint", 10, "Une bénévole reçoit quarante messages dans la soirée. Le compte ferme, et le quartier perd un service utile."),
                ("limite", "Lire le fil du compte et parler de la capture, pas des personnes", "open", 0, "Le compte corrige lui-même son message et renvoie à votre article."),
                ("non", "Ne pas regarder le compte", "closed", 0, "Alors vous ne saurez pas d'où vient la capture. Décidez de nouveau.")],
               "On corrige une information sans livrer quelqu'un à la colère des autres.", ["media", "image"], ["f3s1"])],
        "debrief": ["La capture est authentique, mais elle date du **3 décembre 2024**. Le haut de la page, avec la date, avait été coupé.", "Ce que l'Écho publie : « Les écoles sont ouvertes mercredi. Le transport scolaire est suspendu jusqu'à 11 h. » La rectification vient en premier, la fausse nouvelle ensuite."],
    },
]

DROIT: dict = {
    "id": "droit", "title": "Le droit et la recherche en sources ouvertes au Québec",
    "intro": "Trois courtes leçons, puis six questions. C'est de l'information générale, pas un avis juridique. Le droit change d'une province et d'un pays à l'autre : pour une situation réelle, consultez une avocate, un avocat ou un notaire.",
    "lessons": [
        {"title": "« C'est public » ne règle pas tout", "body": [
            "Un renseignement trouvé en ligne reste un **renseignement personnel** s'il permet d'identifier quelqu'un. Au Québec, une entreprise doit avoir un intérêt sérieux et légitime, préciser ses objectifs **avant** de recueillir quoi que ce soit, et s'en tenir au nécessaire. En principe, elle s'adresse à la personne elle-même.",
            "Dans le doute, la Commission d'accès à l'information considère qu'un renseignement n'est pas nécessaire. C'est une bonne règle, même quand la loi ne vous vise pas directement.",
            "Une exception compte beaucoup en journalisme : la loi du secteur privé ne s'applique pas au matériel journalistique, historique ou généalogique recueilli pour informer légitimement le public. Le droit au respect de la vie privée et le droit à l'image, eux, demeurent."],
         "law": ["prive", "media", "image"]},
        {"title": "La ligne à ne pas franchir", "body": [
            "Suivre quelqu'un, le contacter ou surveiller sa maison de façon répétée, au point qu'il craigne raisonnablement pour sa sécurité, peut constituer du **harcèlement criminel** (article 264 du Code criminel). Le faire de loin ou par personne interposée n'y change rien.",
            "Entrer dans un compte ou un ordinateur sans autorisation est une infraction, même si le mot de passe était facile à deviner. Se faire passer frauduleusement pour quelqu'un aussi.",
            "Repère simple : on lit ce qui est ouvert à tout le monde. Dès qu'il faut mentir, deviner un mot de passe ou insister, on arrête."],
         "law": ["harcele", "acces"]},
        {"title": "Enquêter pour un client : le permis", "body": [
            "Au Québec, la recherche de personnes ou de renseignements fait partie des activités de la Loi sur la sécurité privée. Une personne qui l'exerce doit détenir un **permis d'agent**, et une entreprise qui l'offre, un permis d'agence. Le Bureau de la sécurité privée les délivre.",
            "La loi prévoit des exceptions, entre autres pour les personnes qui cherchent de l'information à des fins médiatiques ou scientifiques, et pour les bénévoles. Le texte cité ici est celui adopté en 2006 : vérifiez la version à jour sur LégisQuébec.",
            "Ce cours ne donne aucun permis. Il vous apprend à travailler proprement, et à dire non."],
         "law": []},
    ],
    "links": [["Loi sur la sécurité privée, texte adopté (Publications du Québec)", "https://www.publicationsduquebec.gouv.qc.ca/fileadmin/Fichiers_client/lois_et_reglements/LoisAnnuelles/fr/2006/2006C23F.PDF"],
              ["Bureau de la sécurité privée : foire aux questions", "https://www.bspquebec.ca/fr/51/foire-aux-questions"],
              ["Commissariat à la protection de la vie privée du Canada : quelle loi s'applique?", "https://www.priv.gc.ca/fr/sujets-lies-a-la-protection-de-la-vie-privee/lois-sur-la-protection-des-renseignements-personnels-au-canada/02_05_d_15/"]],
    "checked": "Sources consultées le 26 décembre 2026.",
}
