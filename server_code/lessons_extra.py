"""Worked examples and extra quiz questions for the 24 original lessons (course expansion, 2026-11-28).

Content only. lessons_content.py merges EXTRA into its MODULES at import time: `example` is added to the lesson
and `quiz` items are appended to its quiz. Every person, company and site in an example is fictional
(the reserved .example domain), like the case files.
"""

EXTRA: dict = {
    "m1l1": {
        "example": {
            "title": "From a vague request to an answerable question",
            "steps": [
                "The client, a small landlord, says: *\"Find out everything about the man who wants to rent my flat.\"* That is not a question, it's a fishing trip.",
                "You ask what decision the client has to make. Answer: whether the applicant's stated employer and income are real. Now the question is: **Does Daniel Ferris work at Northgate Dental, as he claims?**",
                "Selectors you already have: full name, the employer's name, a mobile number from the application, a city.",
                "Sources that could answer it: the clinic's own staff page, a professional-network profile, a dental regulator's public register (if he's a licensed clinician), local news.",
                "Collect: the clinic site lists *D. Ferris, practice manager*; the professional profile matches the city and start date. Stop: the question is answered with two independent sources."
            ],
            "result": "Two sources agree, so you report it as confirmed. You did not need, and did not collect, his relationships, address history or social life. Scope protects the client and the applicant."
        },
        "quiz": [
            {"q": "A client says 'find everything about him'. What is your first move?",
             "options": ["Run every tool you have", "Ask what decision they need to make and turn it into one answerable question",
                         "Search his family members first", "Buy a data-broker report"],
             "answer": 1, "why": "Planning comes first. A question tied to a real decision keeps the work lawful, proportionate and finishable."}
        ],
    },
    "m1l2": {
        "example": {
            "title": "Screening a job before you accept it",
            "steps": [
                "Request: a man wants the current address of his sister, saying the family 'lost touch' after an argument.",
                "Purpose check: there is no legal process (no will to execute, no court papers to serve). The only reason given is personal contact.",
                "Risk check: adults who cut contact may have done so to escape abuse. You can't tell from the request which story is true.",
                "Proportionate alternative: offer to pass a letter through a neutral route (a lawyer, or a reunion service that asks the other person first) so **she decides** whether to reply.",
                "Record the decision: date, request, reason for declining the address search, alternative offered."
            ],
            "result": "You decline to hand over an address and offer a consent-based route instead. Legitimate clients usually accept that; those who push back have told you something."
        },
        "quiz": [
            {"q": "Which approach respects the other person's choice when someone wants to 'reconnect'?",
             "options": ["Give the client the address and let them decide", "Pass a message through a neutral route so the other person chooses whether to reply",
                         "Post the person's photo online asking for help", "Phone their employer"],
             "answer": 1, "why": "A consent-based route lets the located person decide. Handing over an address removes that choice and can put them at risk."}
        ],
    },
    "m1l3": {
        "example": {
            "title": "Setting up a clean research session",
            "steps": [
                "Open a dedicated browser profile called *Research* that has never signed into your personal email, social or shopping accounts.",
                "Turn on your VPN, then check what sites see by visiting an IP-lookup page: it should not show your office or home network.",
                "Before visiting a professional network, read whether it shows profile viewers. If it does, view through a search engine result or archive instead.",
                "Read the subject's blog through the Wayback Machine first. Only visit the live page if the archive is missing something you need.",
                "Log each step with time, URL and what you saw."
            ],
            "result": "You see what you need without your name appearing in a 'who viewed your profile' list or in a small site's logs."
        },
        "quiz": [
            {"q": "Why use a browser profile that has never been signed into your personal accounts?",
             "options": ["It loads pages faster", "Platforms can't link your research visits to your real identity through cookies and logins",
                         "It makes searches more accurate", "It's required by law"],
             "answer": 1, "why": "Logged-in sessions and cookies tie activity to you. A clean profile keeps your research separate from your identity."}
        ],
    },
    "m2l1": {
        "example": {
            "title": "Building a dork step by step",
            "steps": [
                "Question: has the charity *Harbourlight Trust* published its trustees' names anywhere?",
                "Start broad: `\"Harbourlight Trust\"` gives 4,000 results, mostly a hotel with a similar name.",
                "Exclude the noise: `\"Harbourlight Trust\" -hotel -booking`.",
                "Hunt documents: add `filetype:pdf` and you find an annual report PDF.",
                "Narrow to the regulator: `\"Harbourlight Trust\" site:gov.uk` (or your country's charity regulator) finds the official register entry.",
                "Repeat the best dork on a second engine to catch what the first one missed."
            ],
            "result": "The annual report lists five trustees, and the regulator's register confirms them: two sources, one of them official."
        },
        "quiz": [
            {"q": "Your search for a charity is flooded by a hotel with a similar name. Best fix?",
             "options": ["Give up on that engine", "Add -hotel and other exclusions to the quoted name",
                         "Search only images", "Remove the quotes"],
             "answer": 1, "why": "Excluding the namesake's typical words with a minus sign removes the noise while keeping the exact name."}
        ],
    },
    "m2l2": {
        "example": {
            "title": "Why one engine is never enough",
            "steps": [
                "You search a rare username on Google: two results.",
                "The same query on Bing returns a forum profile Google hasn't indexed.",
                "A privacy-focused engine and a regional engine (for a subject abroad) turn up a local classifieds post.",
                "You search inside the platforms themselves (forum search, the social network's own search) for posts engines don't index.",
                "You compare: each engine found something the others missed."
            ],
            "result": "Five sources instead of two. Engines index the web differently, so repeating key searches elsewhere is routine, not paranoia."
        },
        "quiz": [
            {"q": "Why repeat an important search in a regional engine when the subject lives abroad?",
             "options": ["Regional engines are always faster", "Local engines may index local sites, languages and classifieds that global engines miss",
                         "It's the only legal option", "Global engines block foreign names"],
             "answer": 1, "why": "Indexes differ. Regional engines often cover local-language sites better."}
        ],
    },
    "m2l3": {
        "example": {
            "title": "Preserving a page before it disappears",
            "steps": [
                "A seller's page claims a product is 'certified'. The client expects the claim to vanish once complaints start.",
                "Submit the URL to the Wayback Machine's *Save Page Now* and to archive.today: you now have two independent public captures with their own timestamps.",
                "Take your own full-page capture showing the URL and your computer's date and time, and save the page's HTML.",
                "Note the capture times in UTC in your log, with links to both archive copies.",
                "Two days later the claim is gone from the live page. Your captures and the public archives still show it."
            ],
            "result": "You can prove what the page said and when, from three captures, two of them made by neutral third parties."
        },
        "quiz": [
            {"q": "Why submit a page to a public archive as well as taking your own screenshot?",
             "options": ["Screenshots are illegal", "A neutral third party's timestamped copy is harder to dispute than yours alone",
                         "Archives make the page load faster", "It deletes the original"],
             "answer": 1, "why": "Independent captures support your own. A court or client can check them without trusting you alone."}
        ],
    },
    "m3l1": {
        "example": {
            "title": "Pivoting from one rare username",
            "steps": [
                "A fraud complaint names a seller only as `velvetfox_77`.",
                "Run it through WhatsMyName: hits on a forum, a photo site and a gaming profile.",
                "Check each hit is the same person, not a coincidence: the forum and photo site share the same avatar and both mention Leeds.",
                "The gaming profile has a different avatar, a different country and a 2011 join date with no overlap. Treat it as unconfirmed.",
                "The photo site links a personal blog, which gives a first name."
            ],
            "result": "Two profiles confirmed by shared details, one parked as unconfirmed. A username match alone is a lead, never proof."
        },
        "quiz": [
            {"q": "WhatsMyName finds the same username on five sites. What next?",
             "options": ["Report all five as the subject", "Check each one for shared details (photo, location, writing, dates) before linking it",
                         "Message each account", "Ignore the results"],
             "answer": 1, "why": "Usernames collide. Each account needs its own corroborating detail before you attribute it."}
        ],
    },
    "m3l2": {
        "example": {
            "title": "Checking an email address without touching the person",
            "steps": [
                "Selector: `r.mendes.design@mail.example` from an invoice.",
                "Search the full address in quotes on two engines: it appears on a portfolio site's contact page.",
                "Check Have I Been Pwned: it was in one public breach notice from 2021. That tells you the address existed then; you don't download or use breached data.",
                "Check whether the domain is a free mail provider or a business domain (a business domain leads to WHOIS and the company site).",
                "Note what you did NOT do: no password reset tricks, no messages, no buying leaked data."
            ],
            "result": "The address is tied to a named designer's public portfolio and existed by 2021. Enough for the client's question, with nothing unlawful done."
        },
        "quiz": [
            {"q": "Have I Been Pwned shows an address in a breach. What may you lawfully conclude?",
             "options": ["You can now download the breach and read their password", "The address existed at the time of that breach",
                         "The person is a criminal", "The address is no longer used"],
             "answer": 1, "why": "Breach notices show the address existed and was exposed. Obtaining or using the stolen data itself is off-limits."}
        ],
    },
    "m3l3": {
        "example": {
            "title": "Confirming a judgment in court records",
            "steps": [
                "Question: does *Pell Roofing* have unpaid court judgments against it?",
                "Search the court portal for the company's exact registered name, then for its trading name.",
                "Two cases appear. Open each: check the party name, the address and the company number match your company, not a namesake.",
                "Read the outcome, not just the filing: one case was settled and dismissed, one ended in a judgment in 2025.",
                "Cite the court, file number and date for each so the client can check them."
            ],
            "result": "One confirmed judgment, one dismissed claim. Reading outcomes stops you reporting a settled dispute as a debt."
        },
        "quiz": [
            {"q": "A court search shows a case against your subject. What must you check before reporting it?",
             "options": ["Nothing, a case is a case", "That the party really is your subject and what the outcome was",
                         "Only the filing date", "The judge's name"],
             "answer": 1, "why": "Namesakes and dismissed claims are common. Identity and outcome decide whether it matters."}
        ],
    },
    "m4l1": {
        "example": {
            "title": "Mapping a public profile in ten minutes",
            "steps": [
                "Profile: a public account for a claimed contractor who took a deposit and vanished.",
                "Record the stable ID (the numeric user ID or URL), not only the display name, which can change.",
                "Read the bio: trade, city, a link to a business page.",
                "Scan tagged photos and public comments: a van with a company name appears in three posts.",
                "List linked accounts (bio links, cross-posts) and archive the profile before anything else."
            ],
            "result": "A business name from the van and a stable account ID: two solid pivots to registry and court searches."
        },
        "quiz": [
            {"q": "Why record a profile's numeric ID or permanent URL?",
             "options": ["It's prettier", "Display names and handles can change; the stable ID lets you find the same account later",
                         "It reveals the password", "Platforms require it"],
             "answer": 1, "why": "Handles change. The underlying ID ties your evidence to the same account over time."}
        ],
    },
    "m4l2": {
        "example": {
            "title": "Testing an alibi with a timeline",
            "steps": [
                "Claim: a worker on sick leave says he was bedridden all week.",
                "List every public post that week with its timestamp, converted to one time zone (UTC).",
                "Mark the location clues in each: a gym check-in Tuesday 07:10, a 5 km run photo Thursday.",
                "Check the dates are when things happened, not just when they were posted (a 'throwback' post proves nothing about this week).",
                "Write facts and assessments separately: *posted a run photo on Thursday* (fact) vs *likely ran that day* (assessment)."
            ],
            "result": "A clear table the client can rely on, with the honest caveat that posting time and event time may differ."
        },
        "quiz": [
            {"q": "Why convert all post times to one time zone?",
             "options": ["It's tidier", "Platforms show times in the viewer's zone; mixing zones can shift events by hours or days",
                         "UTC is required by law", "It hides your location"],
             "answer": 1, "why": "A post at 23:30 in one zone is the next day in another. One reference zone keeps the timeline honest."}
        ],
    },
    "m4l3": {
        "example": {
            "title": "Checking a suspicious dating profile",
            "steps": [
                "Profile: 'Dr. Michael', a surgeon abroad, three photos, very new account.",
                "Reverse-search each photo (crop to the face, try mirrored): one matches a model's portfolio from 2019.",
                "Read the account's age and activity: created three weeks ago, no friends from his claimed hometown.",
                "Search a phrase from his messages: the same script appears on a scam-report forum.",
                "Report to the platform and advise the client to stop sending anything."
            ],
            "result": "Stolen photos, a new account and a known script: three independent red flags that point to a romance scam."
        },
        "quiz": [
            {"q": "Which combination most strongly suggests a fake profile?",
             "options": ["Many friends and an old account", "Stolen photos, a brand-new account and a message script found on scam forums",
                         "A typo in the bio", "A private friends list"],
             "answer": 1, "why": "Independent signals that agree are strong. Any one alone could be innocent."}
        ],
    },
    "m5l1": {
        "example": {
            "title": "Finding where a photo first appeared",
            "steps": [
                "A 'just happened' photo of a burning warehouse is going viral.",
                "Run it through Google Lens, Bing Visual Search, Yandex and TinEye.",
                "Sort TinEye results by oldest: a copy from three years earlier on a regional news site.",
                "Open the old article: the photo is credited to a named photographer at a different fire.",
                "Archive both the old article and the viral post."
            ],
            "result": "The photo is old and from another event. You have the earliest copy and its credit to prove it."
        },
        "quiz": [
            {"q": "In a reverse image search, which result usually matters most?",
             "options": ["The most popular copy", "The oldest copy", "The highest resolution copy is always the source", "The first result"],
             "answer": 1, "why": "The earliest appearance is usually closest to the source and its original context."}
        ],
    },
    "m5l2": {
        "example": {
            "title": "Reading what a file says about itself",
            "steps": [
                "The client sends a photo as an original file (not a screenshot or a messaging-app copy).",
                "Open it in an EXIF reader: camera model, date taken, GPS coordinates and editing software.",
                "Compare the 'date taken' with the date the client says it was taken: they match.",
                "Note the software field says a phone's built-in camera app, not an editor.",
                "Remember metadata can be edited: treat it as one clue, and check it against the scene (weather, shadows, signs)."
            ],
            "result": "Metadata supports the client's account, and you say so carefully: 'consistent with', not 'proves'."
        },
        "quiz": [
            {"q": "Metadata says a photo was taken on 3 May. How should you report it?",
             "options": ["As proven fact", "As consistent with 3 May, since metadata can be edited, and check it against other clues",
                         "As meaningless", "As proof of forgery"],
             "answer": 1, "why": "EXIF is useful but editable. Corroborate it with what the image itself shows."}
        ],
    },
    "m5l3": {
        "example": {
            "title": "Verifying a protest video",
            "steps": [
                "Split the video into key frames with the InVID-WeVerify plugin.",
                "Reverse-search the frames: no earlier copies, which suggests it is new.",
                "Read the scene: a shop sign, a tram line and a church tower.",
                "Find the uploader's first post of it and their history: a local account active for years in that city.",
                "Match the street on maps and street-level imagery."
            ],
            "result": "New footage, a credible first uploader and a matched location. You can describe it as verified, with your steps."
        },
        "quiz": [
            {"q": "Why extract key frames from a video?",
             "options": ["To shrink the file", "So you can reverse-search stills and spot earlier copies of the footage",
                         "To remove sound", "Because videos can't be watched online"],
             "answer": 1, "why": "Reverse image engines search stills. Key frames let you find older versions of the same footage."}
        ],
    },
    "m6l1": {
        "example": {
            "title": "Reading a photo for location clues",
            "steps": [
                "Photo: a street corner, no caption.",
                "List text first: a pharmacy sign in Portuguese, a phone number starting +351 on a van.",
                "List infrastructure: black-and-white kerbs, traditional cobbled pavements (calçada).",
                "List the natural scene: palm trees and steep hills.",
                "Combine: likely Portugal, a hilly town. Now search the pharmacy name on a map."
            ],
            "result": "From the whole world to one country and a short list of towns, before you even open a map."
        },
        "quiz": [
            {"q": "Which clue usually narrows a location fastest?",
             "options": ["The colour of the sky", "Readable text: signs, phone numbers, shop names",
                         "The type of clouds", "People's clothing"],
             "answer": 1, "why": "Text gives language, country codes and names you can search directly."}
        ],
    },
    "m6l2": {
        "example": {
            "title": "Matching a photo to the map",
            "steps": [
                "From the clues you have a pharmacy name in a hilly Portuguese town.",
                "Search the name on a map: three branches.",
                "Open street-level imagery at each: the second branch has the same tiled facade and lamp post.",
                "Check the angle: the photographer stood on the opposite pavement, facing north-east.",
                "Confirm with satellite view: the roof shapes and the small square match."
            ],
            "result": "A confirmed location with coordinates and a description of the matched features, so anyone can reproduce it."
        },
        "quiz": [
            {"q": "You think you've found the spot. What makes a geolocation convincing?",
             "options": ["A gut feeling", "Several independent features matching (buildings, poles, roofs) that others can check",
                         "One similar tree", "The photo's file name"],
             "answer": 1, "why": "Multiple matched features, shown side by side, make a geolocation reproducible."}
        ],
    },
    "m6l3": {
        "example": {
            "title": "Estimating the time from a shadow",
            "steps": [
                "You've geolocated a photo to a known street, and the street runs exactly north to south.",
                "A lamp post's shadow points north-east, so the sun is in the south-west.",
                "In SunCalc, set the location and the claimed date, then drag the time until the shadow direction matches.",
                "The match falls around 15:00 to 15:30 local time.",
                "The claim was 'taken at 9 in the morning': a morning sun would throw shadows to the west, so the claim doesn't fit."
            ],
            "result": "The photo was most likely taken mid-afternoon, not in the morning. Report the method and the range, not a single minute."
        },
        "quiz": [
            {"q": "In the northern hemisphere, a shadow pointing west suggests...",
             "options": ["Evening", "Morning (the sun is in the east)", "Midnight", "Nothing at all"],
             "answer": 1, "why": "Shadows fall away from the sun. A morning sun in the east throws shadows west."}
        ],
    },
    "m7l1": {
        "example": {
            "title": "Walking a company back to people",
            "steps": [
                "A supplier, *Brightline Trading Ltd*, wants a large advance payment.",
                "Look it up in the official registry: incorporated four months ago, one director, a virtual-office address.",
                "Search the director's name in the registry: six other companies, four already dissolved within two years.",
                "Check OpenCorporates for the same director in other countries.",
                "Search the address: 900 companies share it, which is normal for a virtual office but means it tells you nothing about the business."
            ],
            "result": "A brand-new firm run by a serial director of short-lived companies. That's a risk signal for the client, not proof of fraud."
        },
        "quiz": [
            {"q": "A director has run several companies that were dissolved quickly. How do you report it?",
             "options": ["As proof of fraud", "As a risk signal that needs explaining, alongside the facts",
                         "As irrelevant", "As a crime"],
             "answer": 1, "why": "Patterns raise questions; they don't prove intent. Report facts, then your assessment."}
        ],
    },
    "m7l2": {
        "example": {
            "title": "Linking websites through shared infrastructure",
            "steps": [
                "Suspicious shop: `cheap-bikes-now.example`.",
                "WHOIS: registered last month, registrant hidden by a privacy service.",
                "View the page source: an analytics ID `G-4XK29PQ1` and an ad tag.",
                "Search the ID in a source-code search or urlscan.io: two other shops use it.",
                "crt.sh shows certificates for all three issued within the same week."
            ],
            "result": "Three shops, one operator. Shared tracking IDs and certificate timing link sites even when WHOIS is hidden."
        },
        "quiz": [
            {"q": "WHOIS is hidden by a privacy service. Which clue can still link sites to one owner?",
             "options": ["The font", "A shared analytics or ad tracking ID in the page source", "The domain's length", "The colour scheme"],
             "answer": 1, "why": "Tracking IDs belong to one account. Sites sharing one often share an operator."}
        ],
    },
    "m7l3": {
        "example": {
            "title": "Checking assets for a judgment creditor",
            "steps": [
                "A court has already ordered a debtor to pay. The client's lawyer asks whether there are assets worth enforcing against.",
                "Search property records in the debtor's county for their exact name and middle initial.",
                "Search the business registry: the debtor is a director and shareholder of an active company.",
                "Search aircraft and vessel registries by name (both are public in many countries).",
                "Report only what is public and relevant to enforcement, with sources, to the lawyer."
            ],
            "result": "A house and a company shareholding: enough for the lawyer to choose an enforcement step. No bank details were sought: getting those by pretexting is illegal."
        },
        "quiz": [
            {"q": "Which asset information can an investigator lawfully find in public sources?",
             "options": ["Bank balances by calling the bank", "Property ownership, company shareholdings and registered vehicles or vessels where registries are public",
                         "Credit card numbers", "Tax returns"],
             "answer": 1, "why": "Registries are public. Financial account details are protected; getting them by deception is a crime in many places."}
        ],
    },
    "m8l1": {
        "example": {
            "title": "Knowing whether you need a licence",
            "steps": [
                "You want to take paid work finding information for clients in Ontario.",
                "Check the province's rules: Ontario's Private Security and Investigative Services Act requires private investigators to hold a licence.",
                "Note what triggers it: doing investigations for pay for someone else, not researching for your own employer's journalism or yourself.",
                "Plan the steps: required training, the exam, then a licence through an agency or as a sole operator.",
                "Until licensed, practise on the case files here, volunteer at ethical events like Trace Labs, or work in-house research roles that don't need one."
            ],
            "result": "You know the rule where you work before you take a client's money. Licensing rules differ by state and province, so always check yours."
        },
        "quiz": [
            {"q": "Before taking paid investigation work for clients, you should...",
             "options": ["Just start: OSINT is public", "Check whether your state or province requires a private investigator licence",
                         "Only work at night", "Use a fake company name"],
             "answer": 1, "why": "Many jurisdictions license paid investigators. Working unlicensed can be an offence and can taint the evidence."}
        ],
    },
    "m8l2": {
        "example": {
            "title": "Grading two sources with the Admiralty code",
            "steps": [
                "Source 1: a government business register entry. Long, reliable track record: reliability **A**. The fact is confirmed by the company's own filing: credibility **1**. Grade **A1**.",
                "Source 2: an anonymous forum post claiming the director 'ran off with money'. Unknown author: reliability **F**. Not confirmed elsewhere: credibility **6**. Grade **F6**.",
                "Grade the source and the information separately: a reliable source can still be wrong on one point.",
                "In the report, the register fact goes in findings; the forum claim goes in a 'leads not confirmed' section, if anywhere."
            ],
            "result": "The reader sees at a glance what's solid and what's rumour."
        },
        "quiz": [
            {"q": "In the Admiralty code, a grade like B3 combines...",
             "options": ["Date and place", "The source's reliability (letter) and the information's credibility (number)",
                         "Two different sources", "Price and speed"],
             "answer": 1, "why": "The letter grades the source's track record; the number grades this particular piece of information."}
        ],
    },
    "m8l3": {
        "example": {
            "title": "Writing a one-page BLUF summary",
            "steps": [
                "Bottom line first: *Brightline Trading Ltd is four months old and its sole director has run four companies that dissolved within two years. We assess the risk of non-delivery as high.*",
                "Scope: what you were asked, what you searched, dates, what you did not look at.",
                "Key findings, each with its source and grade.",
                "Assessment, labelled as your judgement, with a confidence word (likely, very likely...).",
                "Appendix: the captures, hashes and log."
            ],
            "result": "The client can act after reading three lines, and a lawyer can check every claim in the appendix."
        },
        "quiz": [
            {"q": "What belongs in a report's scope section?",
             "options": ["Your hourly rate", "What you were asked, what you searched and what you did not cover",
                         "Gossip about the subject", "Your other clients"],
             "answer": 1, "why": "Scope tells the reader the limits of the work, so nobody mistakes 'not found' for 'doesn't exist'."}
        ],
    },
}
