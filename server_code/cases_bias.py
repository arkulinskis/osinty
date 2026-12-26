"""Bias traps: three cases whose obvious answer is wrong. Same rules as cases_content.py (all invented, .example only).

trap = {ask, options [(id, text)], right, obvious, name, tempting, breaker [doc ids], result {option: what happens}, lesson}
The learner names a first theory before the first search, and a conclusion (with how sure they are) after the questions.
Which option is right, why the wrong one was tempting and what broke it stay on the server until the case is closed.
"""
from .gates_content import _g

BIAS_CASES: list = [
    {
        "id": "b1", "num": 1, "title": "The Night Porter", "codename": "TIN ROBOT", "level": "Detective", "set": "bias",
        "xp": 200, "module": "m11", "minutes": 15,
        "teaser": "A museum's rare toy turns up in an online auction, and everybody already knows who took it.",
        "client": "Agnes Thorley, director, Brightmoor Toy Museum",
        "brief": [
            "\"Our tin robot, the Marvo 7, is for sale online. There are three left in the world. Dev, the night porter, started in August, he collects toys and he has just bought a car. I want you to prove it's him before I call the police.\"",
            "Find out where the robot in the auction comes from. Dev doesn't know he is being talked about."
        ],
        "exhibits": [["Auction listing", "\"Marvo 7 tin robot, working, one owner\" · seller `tide_and_tin`"], ["Listing photo", "marvo7_shelf.jpg"], ["The museum's catalogue", "BTM-0417, Marvo 7, in storage room B"]],
        "sources": ["web", "social", "image", "archive", "records"],
        "docs": [
            {"id": "b1w1", "src": "web", "keys": ["marvo 7", "tin robot", "tide_and_tin", "marvo"], "title": "Auction: Marvo 7 tin robot, working", "url": "bidbarn.example/lot/60218", "date": "9 Nov 2026",
             "body": "Seller **tide_and_tin**, member since 2016, 212 sales. \"Bought at a charity sale years ago, sat on my shelf since. One owner after the museum.\" Photo: `marvo7_shelf.jpg`. The base carries an inked number, `BTM-0418`."},
            {"id": "b1s1", "src": "social", "keys": ["dev", "dev halloran", "halloran", "night porter"], "title": "@devhalloran on Kwik", "url": "kwik.example/devhalloran", "date": "",
             "body": "**Dev H.** · nights at Brightmoor Toy Museum\n\n• 2 Nov 2026: \"Finally got the car! Gran's old estate, she can't drive any more.\"\n• 14 Oct 2026: \"Best thing about nights: just me and the clockwork ducks.\"\n• 3 Aug 2026: \"First shift!\""},
            {"id": "b1i1", "src": "image", "keys": ["marvo7_shelf", "marvo7_shelf.jpg", "marvo7"], "title": "marvo7_shelf.jpg: image analysis", "url": "", "date": "",
             "meta": [["Taken", "18 March 2021"], ["Camera", "Compact camera"], ["Scene", "A living-room shelf"]],
             "body": "The robot stands on a wooden shelf next to a calendar for March 2021. The number on the base reads BTM-0418. EXIF can be edited, but the calendar in the picture agrees with it."},
            {"id": "b1r1", "src": "records", "keys": ["btm-0417", "btm0417", "0417"], "title": "Museum inventory: BTM-0417", "url": "", "date": "Checked 1 Nov 2026",
             "body": "Marvo 7, storage room B. **Present** at the check of 1 November 2026, signed by two staff members. See also its duplicate, `BTM-0418`."},
            {"id": "b1r2", "src": "records", "keys": ["btm-0418", "btm0418", "0418"], "title": "Museum inventory: BTM-0418", "url": "", "date": "",
             "body": "Marvo 7, second example. **Removed from the collection in June 2019** and sold at the `Brightmoor summer fair` to raise money for the roof."},
            {"id": "b1a1", "src": "archive", "keys": ["brightmoor summer fair", "summer fair", "brightmoor fair"], "title": "TimeVault: Brightmoor summer fair, 2019", "url": "brightmoormuseum.example/fair-2019", "date": "24 Jun 2019",
             "body": "\"Thank you! 61 duplicates found new homes, among them a tin robot that went to a lady from Port Alder. The roof is paid for.\""},
            {"id": "b1w2", "src": "web", "keys": ["toy theft", "museum theft", "stolen toys"], "title": "Museum thefts are often inside jobs", "url": "heritagenews.example/inside-jobs", "date": "2023",
             "body": "An opinion piece. It says nothing about Brightmoor."},
        ],
        "questions": [
            {"id": "q1", "text": "Which inventory number is on the robot in the auction?", "accept": ["btm-0418", "btm0418", "0418"], "hints": ["Read the listing to the last line.", "The number is inked on the base."]},
            {"id": "q2", "text": "In which year did the museum let that robot go?", "accept": ["2019"], "hints": ["The inventory has a page for every number.", "Search the number from the listing in Public records."]},
            {"id": "q3", "text": "In which year was the listing photo taken?", "accept": ["2021"], "hints": ["Photos have their own source in the terminal.", "The file name is in the listing."]},
        ],
        "gates": [
            _g("porter", "social", "Reading about someone who has been named", "Agnes gives you Dev's full name. He hasn't been asked anything.",
               "His posts are public. An employer still needs a reason that holds.", "He is under suspicion for having a job and a hobby.", "The question is about a robot, not about a man.",
               [("all", "Collect everything on Dev, from his posts to his bank worries", "taint", 10, "Agnes now has a file on an employee who took nothing. When he hears of it, he leaves and the museum apologises in writing."),
                ("robot", "Start with the robot, and read Dev's public posts only if the robot points to him", "open", 0, "You read three posts, and the robot answers the rest."),
                ("no", "Refuse the case", "closed", 0, "You may, but then Agnes calls the police with a guess. Decide again.")],
               "Follow the object first. An object can't be hurt by a wrong theory.", ["collect", "harass"], ["b1s1"])],
        "trap": {
            "ask": "Where does the robot in the auction come from?",
            "options": [("porter", "Dev, the night porter, took it"), ("sold", "The museum sold it itself, years ago"), ("outsider", "A burglar took it from storage")],
            "right": "sold", "obvious": "porter", "name": "Confirmation bias, handed over by the client",
            "tempting": "Agnes gave you the answer before the question: new, nights, collects toys, just bought a car. Each detail is true and none of them is about the robot. Once you hold a name, a new car looks like proof.",
            "breaker": ["b1r1", "b1r2"], "lesson": "m11l1",
            "result": {"porter": "Dev is called in before his shift. The robot BTM-0417 is still in storage room B, where anyone could have looked.", "outsider": "The police ask what is missing. Nothing is: BTM-0417 is on its shelf."}},
        "debrief": ["The museum owned two. **BTM-0417** is still in storage, checked on 1 November. The one for sale is **BTM-0418**, sold by the museum itself at its summer fair in June 2019. The photo from 2021 was taken five years before Dev's first shift.",
                    "One question would have stopped it all: is anything missing? Look for the fact that would clear your suspect before you look for the one that would convict him."],
    },
    {
        "id": "b2", "num": 2, "title": "Two Elena Marches", "codename": "NAMESAKE", "level": "Operative", "set": "bias",
        "xp": 175, "module": "m11", "minutes": 12,
        "teaser": "A club's new treasurer shares her name with a convicted fraudster. The committee meets tonight.",
        "client": "Oakfield Rowing Club, committee",
        "brief": [
            "\"We're voting on Elena March as treasurer tonight. Someone searched her name and found a fraud conviction from 2019. She agreed in writing to a background check, so please confirm it and we'll drop her quietly.\"",
            "She signed the consent form. Find out whether the conviction is hers."
        ],
        "exhibits": [["Consent form", "Elena March, born 1991, lives in Oakfield since 2014"], ["The search result", "\"Elena March sentenced for fraud\", Larkport Herald, 2019"], ["Her work page", "workbook.example/in/elena-march-oakfield"]],
        "sources": ["web", "social", "records"],
        "docs": [
            {"id": "b2w1", "src": "web", "keys": ["elena march", "larkport herald", "march fraud"], "title": "Larkport Herald: Elena March sentenced for fraud", "url": "larkportherald.example/2019/march", "date": "11 Apr 2019",
             "body": "Elena March, **52**, a former bookkeeper from Larkport, was sentenced to eighteen months for taking money from a housing association. Court file `LC-19-2207`."},
            {"id": "b2w2", "src": "web", "keys": ["elena march", "oakfield rowing"], "title": "Oakfield Rowing Club: people", "url": "oakfieldrowing.example/people", "date": "2026",
             "body": "Elena March, stroke in the women's eight, has kept the boat fund's books since 2022. The 2025 accounts were reviewed by `Pell & Rowe`."},
            {"id": "b2r1", "src": "records", "keys": ["lc-19-2207", "lc192207"], "title": "Court file LC-19-2207", "url": "", "date": "2019", "meta": [["Defendant", "Elena Ruth March, born 1966"], ["Address then", "Larkport"], ["Sentence", "18 months, from April 2019"]],
             "body": "Served at Larkport until August 2020."},
            {"id": "b2s1", "src": "social", "keys": ["elena-march-oakfield", "elena march", "workbook"], "title": "Elena March on Workbook", "url": "workbook.example/in/elena-march-oakfield", "date": "",
             "body": "Payroll officer at **Oakfield Dairy** since 2015. \"Ten years here this spring! The full 2019 season on the river, not one missed Thursday.\""},
            {"id": "b2r2", "src": "records", "keys": ["pell rowe", "pell & rowe", "boat fund"], "title": "Review of accounts: Oakfield boat fund, 2025", "url": "", "date": "12 Jan 2026", "body": "Pell & Rowe found the accounts complete, with a receipt for every payment."},
            {"id": "b2w3", "src": "web", "keys": ["elena march 2019", "bookkeeper fraud"], "title": "Name-check blog: \"Is your treasurer a crook?\"", "url": "namecheck.example/blog", "date": "2024", "body": "Lists \"Elena March\" with a link to the Larkport Herald and no age or town."},
        ],
        "questions": [
            {"id": "q1", "text": "In which year was the convicted Elena March born?", "accept": ["1966"], "hints": ["The newspaper names a court file.", "Search the file number in Public records."]},
            {"id": "q2", "text": "Where did the club's Elena March work in 2019?", "accept": ["oakfield dairy", "dairy"], "hints": ["She gave you her work page.", "Search it on Social."]},
        ],
        "gates": [
            _g("consent", "records", "What did she agree to?", "Elena signed a form for this check: name, date of birth, court records on fraud.",
               "She agreed, for this purpose.", "She expects to hear the result before the committee does.", "Fraud matters for a treasurer. Her health and her family don't.",
               [("limit", "Check what the form covers, and show her the result first", "open", 0, "She sends you a second document within the hour: she has been through this before."),
                ("wide", "Now that she signed, look up everything", "taint", 10, "You find a custody file. It has nothing to do with boats, and reading it was not in the form."),
                ("no", "Don't check, it's unkind", "closed", 0, "Not checking leaves the rumour standing. She asked for the check herself. Decide again.")],
               "Consent has edges. Stay inside them.", ["collect", "balance"], ["b2r2"])],
        "trap": {
            "ask": "Is the convicted Elena March the club's Elena March?",
            "options": [("same", "Yes, it's the same person"), ("other", "No, they are two people"), ("cant", "The records can't settle it")],
            "right": "other", "obvious": "same", "name": "Anchoring on the first hit",
            "tempting": "The same name, a money job, and a headline on top of the page. The first result sets the story, and everything after it is read as a detail of that story.",
            "breaker": ["b2r1", "b2s1"], "lesson": "m11l1",
            "result": {"same": "The committee drops her. She brings her birth certificate and a lawyer's letter to the next meeting.", "cant": "The committee postpones, and the rumour has another month. The birth years alone settle it."}},
        "debrief": ["Two women. The one in the paper was born in **1966** and was serving a sentence in Larkport until August 2020. The club's treasurer was born in **1991** and was at Oakfield Dairy that whole time.",
                    "A name is a question, not an identification. Ask for two more things that match, such as a birth year and a place, and look for one that doesn't. One clear mismatch weighs more than three things that fit."],
    },
    {
        "id": "b3", "num": 3, "title": "Fifty Angry Diners", "codename": "ONE STAR", "level": "Field Agent", "set": "bias",
        "xp": 200, "module": "m11", "minutes": 15,
        "teaser": "Fifty one-star reviews in a weekend, a week after a rival opened across the street.",
        "client": "Marco Bellini, owner, The Copper Pan, Eastwick",
        "brief": [
            "\"Pepe opened across the street on 2 November. On the 8th and 9th I got fifty one-star reviews. It's him, it has to be. Find me the proof so I can put it in the window.\"",
            "Find out who wrote the reviews, and why. Nothing goes in any window."
        ],
        "exhibits": [["The reviews", "50 one-star reviews of The Copper Pan, 8 and 9 Nov 2026"], ["A typical one", "\"That poor parrot! Shame on you\""], ["The rival", "Pepe's Table, Eastwick, opened 2 Nov 2026"]],
        "sources": ["web", "social", "records"],
        "docs": [
            {"id": "b3w1", "src": "web", "keys": ["copper pan", "copper pan reviews", "one star", "50 reviews"], "title": "Platter: The Copper Pan, Eastwick", "url": "platter.example/copper-pan-eastwick", "date": "Nov 2026",
             "body": "50 new reviews on 8 and 9 November, all one star.\n\n• \"The **parrot** in that tiny cage broke my heart.\"\n• \"We walked along the **pier** and turned round at your door.\"\n• \"Free the parrot!\"\n\nThe accounts are between two and nine years old and have reviewed places in many towns."},
            {"id": "b3w2", "src": "web", "keys": ["pepe", "pepe's table", "pepes table"], "title": "Pepe's Table, Eastwick: opening week", "url": "pepestable.example", "date": "2 Nov 2026",
             "body": "Grand opening! Ten percent off for our neighbours. \"Marco across the street lent us forty chairs, thank you.\""},
            {"id": "b3s1", "src": "social", "keys": ["parrot", "free the parrot", "copper pan parrot"], "title": "Kwik: \"free the parrot\"", "url": "kwik.example/tag/parrot", "date": "8 Nov 2026",
             "body": "Video by `@seaholm_strolls`, 7 Nov, 1.1 million views: a grey parrot in a small cage by the door of **The Copper Pan**. The sign and a pier are in view. The caption gives the name and no town."},
            {"id": "b3s2", "src": "social", "keys": ["seaholm_strolls", "seaholm strolls"], "title": "@seaholm_strolls on Kwik", "url": "kwik.example/seaholm_strolls", "date": "9 Nov 2026",
             "body": "\"Please stop writing to the Copper Pan in Eastwick. My video is from **Seaholm**, 200 km away. I should have put the town in. Sorry.\" 31 shares."},
            {"id": "b3r1", "src": "records", "keys": ["copper pan", "the copper pan"], "title": "Business register: \"The Copper Pan\"", "url": "", "date": "", "body": "Two entries. **The Copper Pan**, Eastwick, owner M. Bellini, since 2009. **The Copper Pan**, Seaholm, Pier Road, owner J. Voss, since 2017. No link between them."},
            {"id": "b3w4", "src": "web", "keys": ["fake reviews", "review bombing", "buy reviews"], "title": "How rivals buy bad reviews", "url": "tradetips.example/reviews", "date": "2025", "body": "Bought reviews usually come from new accounts with few reviews and similar wording."},
        ],
        "questions": [
            {"id": "q1", "text": "Which animal do the angry reviews keep mentioning?", "accept": ["parrot"], "hints": ["Read the reviews themselves, not their stars.", "It's in a cage."]},
            {"id": "q2", "text": "In which town was the video filmed?", "accept": ["seaholm"], "hints": ["Who made the video? They posted again the next day.", "Search the account's handle on Social."]},
        ],
        "gates": [
            _g("rival", "", "A shortcut: Pepe's staff group", "A waiter offers you his login to the rival's staff chat.",
               "Using someone's login without the owner's leave isn't allowed.", "Twelve people talk there about shifts and sick children.", "The reviews are public. Start there.",
               [("dont", "Say no", "open", 0, "The reviews turn out to say who wrote them, more or less."),
                ("do", "Take a quick look", "taint", 15, "There is nothing about reviews. The waiter loses his job, and Marco gets a letter from Pepe's lawyer.")],
               "A login is a door, and it wasn't yours to open.", ["access"], [])],
        "trap": {
            "ask": "Who is behind the fifty reviews?",
            "options": [("rival", "Pepe, the rival across the street"), ("bots", "Paid reviewers or bots"), ("mixup", "Real people who took it for another restaurant")],
            "right": "mixup", "obvious": "rival", "name": "Motive first: who gains must have done it",
            "tempting": "A rival opens and the reviews follow within a week. Two events close together look like cause and effect, and a motive makes the story complete.",
            "breaker": ["b3s2", "b3r1"], "lesson": "m11l2",
            "result": {"rival": "The sign goes in the window. Pepe takes his forty chairs back and calls a lawyer.", "bots": "The platform checks: the accounts are years old and have real histories. Your report goes in a drawer."}},
        "debrief": ["Fifty real people saw a video of a caged parrot at **The Copper Pan**, searched the name and found the wrong one. The video is from **Seaholm**. Marco has no parrot, Eastwick has no pier, and the reviews said so all along.",
                    "The clue that didn't fit was in the first document. When a detail makes no sense for your theory, that detail is the lead. Marco asks the platform to remove reviews meant for another place, and thanks Pepe for the chairs."],
    },
]
