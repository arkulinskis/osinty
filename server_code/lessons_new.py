"""Modules 9 to 14 of the Academy (course expansion, 2026-11-28): verification and disinformation, planes and ships,
analysis, evidence and chain of custody, due diligence and sanctions, ethics and wellbeing.

Content only, same shape as lessons_content.MODULES plus `example` (worked example), `mistakes` and `sources`
([label, https url]). Facts were checked against the linked sources; rules that change are marked
"as of November 2026". Examples use fictional people, companies and .example sites.
"""

NEW_MODULES: list = [
    {
        "id": "m9", "num": 9, "title": "Verification & Disinformation", "tag": "Verify", "icon": "check",
        "blurb": "Check viral claims fast, spot AI-made and edited media, and recognise networks of fake accounts.",
        "lessons": [
            {
                "id": "m9l1", "title": "Verifying a viral claim (SIFT)", "minutes": 8,
                "summary": "Four moves that beat most misleading posts: Stop, Investigate the source, Find better coverage, Trace to the original.",
                "body": [
                    "Most false claims online aren't clever fakes. They're real photos, quotes or numbers with the context stripped off. Media-literacy researcher Mike Caulfield's **SIFT** method gives you four quick moves to put the context back.",
                    "**Stop.** If a post makes you angry, scared or desperate to share, that's the moment to slow down. Remind yourself what you're trying to find out. **Investigate the source.** Before reading the claim closely, find out who is making it: open a new tab and search the account or outlet's name. This is called *lateral reading*: professional fact-checkers learn more by reading what others say about a source than by reading the source itself.",
                    "**Find better coverage.** Search the claim itself and see whether reliable outlets or fact-checkers have covered it. Google's Fact Check Explorer searches published fact checks by keyword. If nobody credible is reporting something huge, that silence is information. **Trace claims, quotes and media to the original context.** Follow the screenshot to the original post, the quote to the full speech, the chart to the dataset, the photo to its first appearance.",
                    "SIFT is fast by design: a minute or two for most posts. When it doesn't settle the question, that's when you bring in the heavier tools from the images, video and geolocation modules."
                ],
                "steps": [
                    "Stop: write down the exact claim in one sentence.",
                    "Investigate the source: search who runs the account or outlet, in a new tab.",
                    "Find better coverage: search the claim plus 'fact check', and try Fact Check Explorer.",
                    "Trace: follow every screenshot, quote or photo back to its original, and compare the context."
                ],
                "tools": ["factcheckexplorer", "googlelens", "wayback"],
                "field_note": "A screenshot of a post is not the post. Always find the original, or say you couldn't.",
                "example": {
                    "title": "A 'leaked memo' screenshot",
                    "steps": [
                        "Claim: a screenshot shows a 'leaked memo' in which the fictional *Rivermouth City Council* announces it will close all libraries next month.",
                        "Stop: the post has 20,000 shares and lots of anger. The claim to check: *Did the council decide to close all libraries?*",
                        "Investigate the source: the account posting it was created last week and posts only outrage about the council.",
                        "Find better coverage: no local outlet reports it. The council's own news page has a consultation about *reducing opening hours at two branches*.",
                        "Trace: the memo's wording matches the consultation document, except the words 'two branches' were replaced with 'all libraries'."
                    ],
                    "result": "Misleading: a real consultation, altered. You link the original document so readers can see the difference themselves."
                },
                "mistakes": [
                    "Reading the suspicious page closely instead of leaving it to check who is behind it.",
                    "Treating 'lots of people shared it' as evidence.",
                    "Debunking the wrong thing: check the exact claim, not the general topic."
                ],
                "sources": [
                    ["Mike Caulfield: SIFT (The Four Moves)", "https://hapgood.us/2019/06/19/sift-the-four-moves/"],
                    ["Google Fact Check Tools", "https://toolbox.google.com/factcheck/explorer"]
                ],
                "quiz": [
                    {"q": "What does the S in SIFT stand for, and why?",
                     "options": ["Search: start with a search engine", "Stop: pause before reacting or sharing, especially when a post stirs strong emotions",
                                 "Screenshot: capture first", "Source: always trust the source"],
                     "answer": 1, "why": "Stop comes first because emotional content is designed to be shared before it is checked."},
                    {"q": "What is lateral reading?",
                     "options": ["Reading a page from left to right", "Leaving a source to see what other sources say about it",
                                 "Reading only headlines", "Reading the comments under a post"],
                     "answer": 1, "why": "Fact-checkers open new tabs to research the source, instead of judging it by its own appearance."},
                    {"q": "A huge claim has no coverage from any credible outlet. That means...",
                     "options": ["It must be true and suppressed", "The silence is a signal to be cautious; keep checking before believing or sharing",
                                 "It's definitely false", "Nothing at all"],
                     "answer": 1, "why": "Silence isn't proof either way, but big real events are usually reported. Treat it as a warning sign."},
                    {"q": "The T in SIFT asks you to...",
                     "options": ["Tweet a correction", "Trace claims, quotes and media back to their original context",
                                 "Translate the post", "Tag a fact-checker"],
                     "answer": 1, "why": "Most misleading posts strip context. Tracing to the original puts it back."}
                ]
            },
            {
                "id": "m9l2", "title": "AI-generated and manipulated media", "minutes": 9,
                "summary": "What generators get wrong, what Content Credentials can and can't tell you, and why detectors aren't verdicts.",
                "body": [
                    "Image, voice and video generators can now produce convincing fakes in seconds. Old tells (six fingers, melted text) are fading as the tools improve, so you can't rely on spotting glitches. Verification shifts back to the basics: **where did this come from, who first posted it, and does the scene fit reality?**",
                    "Some cameras, editing apps and AI tools now attach **Content Credentials**, built on the open C2PA standard: signed metadata saying how a file was made and edited. You can inspect a file at contentcredentials.org/verify. Know the limits: C2PA was not designed to judge truth, and credentials are often stripped when files are re-uploaded, converted or screenshotted. **A missing credential proves nothing.** A valid one tells you about the file's history, not whether the scene is honest.",
                    "AI-detection websites give probabilities, not proof, and they're often wrong on compressed or edited files. Treat their output as one weak signal. Stronger checks: reverse-search for earlier versions, look for the same scene from other angles or other people, check the physical details against maps, weather and shadows, and contact the person who supposedly filmed it.",
                    "Remember the opposite danger too: people now dismiss **real** evidence as 'probably AI' when it's inconvenient. Your job is to verify in both directions and show your steps."
                ],
                "steps": [
                    "Find the earliest copy and the first uploader.",
                    "Check for Content Credentials (and note if they're missing, without reading anything into it).",
                    "Look for independent footage or photos of the same moment.",
                    "Check physical details: geolocation, weather, shadows, signs, uniforms.",
                    "Treat detector scores as weak signals; report your method, not a percentage."
                ],
                "tools": ["contentcredentials", "invid", "forensically"],
                "field_note": "Ask 'who else saw this?' A real event usually leaves more than one witness.",
                "example": {
                    "title": "A 'politician at a party' photo",
                    "steps": [
                        "A photo shows a fictional mayor, *Ines Varga*, apparently at a lavish party during a city emergency.",
                        "Reverse search: no copies before today's post. The first uploader is an anonymous account.",
                        "Content Credentials: none (normal for a social media copy, so this tells you nothing).",
                        "Independent sources: the mayor's public schedule and two local reporters' posts put her at an emergency briefing at that hour, on video.",
                        "Details: the background shows a building that doesn't match any venue in the city; the text on a banner is garbled."
                    ],
                    "result": "Very likely fabricated. The strongest evidence is the independent video at the same hour, not the garbled text."
                },
                "mistakes": [
                    "Declaring something fake because an AI detector said '87%'.",
                    "Treating missing Content Credentials as proof of fakery.",
                    "Dismissing real evidence as AI without checking."
                ],
                "sources": [
                    ["C2PA Implementation Guidance", "https://c2pa.org/specifications/specifications/2.2/guidance/Guidance.html"],
                    ["Content Credentials: Verify tool", "https://contentcredentials.org/verify"]
                ],
                "quiz": [
                    {"q": "A viral image has no Content Credentials. What can you conclude?",
                     "options": ["It's AI-generated", "Nothing by itself: credentials are often stripped on upload",
                                 "It's definitely real", "It was made by a phone"],
                     "answer": 1, "why": "Most platforms strip metadata. Absence is not evidence either way."},
                    {"q": "An AI-detection website says a photo is '91% AI'. How should you use that?",
                     "options": ["Publish it as fake", "As one weak signal alongside provenance, independent footage and physical checks",
                                 "Ignore every other check", "As proof for court"],
                     "answer": 1, "why": "Detectors are error-prone, especially on compressed files. They don't replace verification."},
                    {"q": "What is the strongest check for an alleged event photo?",
                     "options": ["Counting fingers", "Independent photos, footage or records of the same moment from other people",
                                 "The file size", "How many likes it has"],
                     "answer": 1, "why": "Independent corroboration is hard to fake and doesn't depend on spotting glitches."},
                    {"q": "Why is 'it's probably AI' also a risk?",
                     "options": ["It isn't", "Real evidence can be wrongly dismissed when it's inconvenient",
                                 "AI is illegal", "It slows down the internet"],
                     "answer": 1, "why": "Verification works both ways: wrongly dismissing real material does harm too."}
                ]
            },
            {
                "id": "m9l3", "title": "Coordinated networks and fake amplification", "minutes": 8,
                "summary": "Recognise groups of accounts acting together: copy-paste text, synchronised timing, recycled profiles.",
                "body": [
                    "A message can look popular because a small group of accounts pushes it together. Platforms call this *coordinated inauthentic behaviour*. Single signals mean little; **patterns across many accounts** are what give a network away.",
                    "Common signals: identical or near-identical text (*copypasta*) posted by many accounts; bursts of posts within the same few minutes; accounts created in the same week; stolen or AI-generated profile photos; handles that are a name plus a string of digits; accounts that were renamed from something unrelated (an old crypto or giveaway account); and accounts that only ever amplify, never converse.",
                    "Method: collect the accounts that pushed the message, then build a simple table (handle, created date, first post, posting times, profile photo source, previous names from archives). Look for clusters. Search distinctive phrases in quotes to find more members.",
                    "Be careful with conclusions. Real people also copy slogans and post at the same time during live events. Describe what you observed and how confident you are. Report networks to the platform; don't harass the accounts or the real people whose photos were stolen."
                ],
                "steps": [
                    "Copy a distinctive phrase from the message and search it in quotes.",
                    "List the accounts posting it with their creation dates and posting times.",
                    "Reverse-search their profile photos and check archives for previous handles.",
                    "Look for clusters and write up what you observed, with a confidence level."
                ],
                "tools": ["wayback", "googlelens", "factcheckexplorer"],
                "field_note": "One account is an anecdote. Forty accounts created the same week, posting the same words within four minutes, is a pattern.",
                "example": {
                    "title": "A hashtag that trended overnight",
                    "steps": [
                        "A hashtag attacking a fictional local business, *Corner Kettle Café*, trends overnight with claims of food poisoning.",
                        "You search the most common sentence in quotes: 63 posts with the exact same wording.",
                        "Table: 51 of the accounts were created in the same ten days; 40 posted between 02:10 and 02:16.",
                        "Profile photos: 30 match stock-photo sites. Archives show 12 accounts were previously named after crypto giveaways.",
                        "The health inspectorate's public database shows no complaints or inspections for the café."
                    ],
                    "result": "You assess it is very likely a coordinated campaign, describe the evidence, and the café reports the accounts to the platform."
                },
                "mistakes": [
                    "Calling every account you disagree with a 'bot'.",
                    "Judging from one account instead of the pattern.",
                    "Contacting or exposing the people whose photos were stolen."
                ],
                "sources": [
                    ["Bellingcat Online Investigations Toolkit", "https://bellingcat.gitbook.io/toolkit"]
                ],
                "quiz": [
                    {"q": "Which is the strongest sign of coordination?",
                     "options": ["One account posting a lot", "Many new accounts posting identical text within minutes of each other",
                                 "A popular hashtag", "Someone using emojis"],
                     "answer": 1, "why": "Patterns across many accounts (age, wording, timing) are what reveal coordination."},
                    {"q": "Why search a distinctive phrase in quotes?",
                     "options": ["To make it trend", "To find other accounts that posted the same copy-pasted text",
                                 "To translate it", "To report it"],
                     "answer": 1, "why": "Copypasta is a fingerprint: exact matches reveal more members of a network."},
                    {"q": "Archives show several accounts were renamed from old crypto-giveaway handles. That suggests...",
                     "options": ["They are journalists", "Recycled or purchased accounts, a common feature of fake networks",
                                 "Nothing", "They're verified"],
                     "answer": 1, "why": "Repurposed accounts are commonly used to look established."},
                    {"q": "Why be careful before calling a group of posts coordinated?",
                     "options": ["Platforms forbid it", "Real people also repeat slogans and post at the same time during live events",
                                 "It's always obvious", "It's illegal to say"],
                     "answer": 1, "why": "Organic crowds can look similar. State what you observed and your confidence."}
                ]
            }
        ]
    },
    {
        "id": "m10", "num": 10, "title": "Planes, Ships & Movement", "tag": "Transport", "icon": "globe",
        "blurb": "How aircraft and ships broadcast their positions, what the data can and can't prove, and the privacy rules around it.",
        "lessons": [
            {
                "id": "m10l1", "title": "Flight tracking basics", "minutes": 8,
                "summary": "ADS-B, registrations and hex codes, history data, and the privacy programs that hide some aircraft.",
                "body": [
                    "Most aircraft broadcast their position, altitude and speed through a system called **ADS-B**. Volunteers' ground receivers pick up those signals, and sites like Flightradar24 and ADS-B Exchange put them on a map. Each aircraft has a **registration** (the tail number, like N123AB or G-ABCD) and a 24-bit **ICAO address** (shown as a six-character hex code) tied to it in the national register.",
                    "Investigators use flight data to check claims (was that charter flight really in Geneva that day?), to support stories about public-interest flights (government aircraft, deportation charters, wildfire tankers) and to understand events. Commercial flights are easy; for private jets, the register links the registration to an owner, often a trust or company, which leads you to corporate records.",
                    "Privacy matters here. In the US, the FAA's **LADD** program (Limiting Aircraft Data Displayed) lets owners ask for their aircraft to be hidden from FAA data feeds that tracking sites use, and the **PIA** program (Privacy ICAO Address) lets eligible US-registered aircraft use a temporary address not linked to the owner in the public register. Some trackers still show unfiltered data. Just because you *can* follow a private individual's plane doesn't mean you *should*: tracking a person's movements can become stalking.",
                    "Limits: coverage gaps over oceans and remote areas, aircraft that turn transponders off, and the fact that a plane's position tells you nothing about who was on board."
                ],
                "steps": [
                    "Identify the aircraft by registration or ICAO hex, not by a photo alone.",
                    "Look up the registration in the national register for the owner of record.",
                    "Pull the flight history for the dates in question and note coverage gaps.",
                    "Never state who was on board from flight data alone."
                ],
                "tools": ["flightradar", "adsbexchange"],
                "field_note": "A plane is evidence of a plane. Passengers need their own evidence.",
                "example": {
                    "title": "Checking a 'business trip' claim",
                    "steps": [
                        "An insurer is checking a fictional company's claim that its jet was grounded for repairs all of March, which is why a contract failed.",
                        "From the company's filings you get the registration. The national register confirms the company owns it.",
                        "Flight history shows four flights in March, including a round trip to a ski resort airport on 14 to 16 March.",
                        "You note a coverage gap on 22 March: no data doesn't mean no flight.",
                        "You report flight activity only. Who flew is a separate question for the insurer's interviews."
                    ],
                    "result": "The 'grounded all March' claim conflicts with recorded flights. The report states that clearly, with the limits."
                },
                "mistakes": [
                    "Saying who was on board from a flight track.",
                    "Treating 'no data' as 'no flight'.",
                    "Tracking a private person's aircraft for no legitimate purpose."
                ],
                "sources": [
                    ["FAA: ADS-B Privacy (LADD and PIA)", "https://www.faa.gov/air_traffic/technology/equipadsb/privacy"],
                    ["NBAA: Limiting Aircraft Data Displayed", "https://nbaa.org/aircraft-operations/security/privacy/limiting-aircraft-data-displayed-ladd/"]
                ],
                "quiz": [
                    {"q": "What does ADS-B do?",
                     "options": ["Records cockpit audio", "Broadcasts an aircraft's position, altitude and speed, which receivers can pick up",
                                 "Lists passengers", "Stores maintenance logs"],
                     "answer": 1, "why": "ADS-B broadcasts flight data; ground receivers feed it to tracking sites."},
                    {"q": "What is the FAA's LADD program?",
                     "options": ["A pilot licence", "A way for owners to limit their aircraft's data shown through FAA feeds",
                                 "A flight school", "A weather service"],
                     "answer": 1, "why": "LADD lets owners request that their aircraft data be limited in FAA data shared with tracking services."},
                    {"q": "A flight track shows a jet landing in Nice. Can you say the CEO was on it?",
                     "options": ["Yes, it's their jet", "No: the track shows the aircraft, not who was aboard",
                                 "Yes, if it was a weekend", "Only if it landed at night"],
                     "answer": 1, "why": "Passengers need separate evidence (photos, statements, records)."},
                    {"q": "There's no tracking data for a plane on one afternoon. What do you conclude?",
                     "options": ["It didn't fly", "Nothing certain: coverage gaps and transponders switched off are possible",
                                 "It crashed", "It was sold"],
                     "answer": 1, "why": "Absence of data is not evidence of absence."}
                ]
            },
            {
                "id": "m10l2", "title": "Ships: AIS, IMO numbers and going dark", "minutes": 9,
                "summary": "How vessels identify themselves, which identifiers survive a rename, and the red flags of deceptive shipping.",
                "body": [
                    "Ships broadcast their position and identity through **AIS** (Automatic Identification System). Sites like MarineTraffic, VesselFinder and Global Fishing Watch map it. Each AIS message carries the ship's name, its **MMSI** (a nine-digit radio identity) and usually its **IMO number**.",
                    "The key fact for investigators: the **IMO number stays with a ship for its whole life**, through changes of name, flag, owner and type. The MMSI usually changes when a ship changes flag, and names can change overnight. So when a vessel 'appears from nowhere', look up its IMO number to see its previous names and owners.",
                    "Deceptive shipping practices that sanctions authorities warn about (the US Treasury, State Department and Coast Guard published a joint advisory in May 2020) include **going dark** (switching AIS off), **spoofing** (broadcasting a false name, MMSI, IMO number or position), ship-to-ship transfers at sea to hide a cargo's origin, and frequent flag or name changes. Reports have even described tankers broadcasting the IMO numbers of scrapped ships.",
                    "AIS gaps have innocent causes too: poor coverage, equipment faults, and some fishing or naval vessels that are allowed to switch off for safety. Report a gap as a gap, then look for an explanation."
                ],
                "steps": [
                    "Start from the IMO number, not the name.",
                    "Pull the vessel's name, flag and owner history.",
                    "Check its AIS track for gaps and unusual meetings with other vessels.",
                    "Check owners and managers against sanctions lists (module 13).",
                    "Write up gaps with possible innocent explanations alongside."
                ],
                "tools": ["marinetraffic", "vesselfinder", "globalfishingwatch"],
                "field_note": "Names are paint. The IMO number is the ship.",
                "example": {
                    "title": "A tanker with a fresh name",
                    "steps": [
                        "A fictional charterer is offered the tanker *Silver Plover*, said to be newly bought by a young company.",
                        "You search its IMO number in a vessel database: two earlier names in five years and three flag changes.",
                        "Under one earlier name the ship was owned by a company that appears on a sanctions list.",
                        "The AIS track shows an 11-day gap last spring in an area known for ship-to-ship transfers.",
                        "You report the history, the gap, and the possible innocent explanations, and flag it for the client's lawyers."
                    ],
                    "result": "The name was new; the ship wasn't. The IMO number connected it to a sanctioned past owner."
                },
                "mistakes": [
                    "Searching a ship by name only and missing its earlier identities.",
                    "Assuming an AIS gap proves wrongdoing.",
                    "Forgetting that AIS data itself can be spoofed."
                ],
                "sources": [
                    ["IMO: Identification number schemes", "https://www.imo.org/en/OurWork/MSAS/Pages/IMO-identification-number-scheme.aspx"],
                    ["OFAC, State and US Coast Guard: Sanctions advisory for the maritime industry (May 2020)", "https://ofac.treasury.gov/recent-actions/20200514"]
                ],
                "quiz": [
                    {"q": "Which identifier stays with a ship through renames and reflagging?",
                     "options": ["Its name", "Its IMO number", "Its MMSI", "Its home port"],
                     "answer": 1, "why": "The IMO number is assigned for the ship's life. Names and MMSIs change."},
                    {"q": "What does 'going dark' mean in shipping?",
                     "options": ["Sailing at night", "Switching off AIS so the ship's position isn't broadcast",
                                 "Painting the hull black", "Entering a storm"],
                     "answer": 1, "why": "Switching AIS off hides movements; it's a red flag, though gaps can be innocent."},
                    {"q": "What is AIS spoofing?",
                     "options": ["Fast sailing", "Broadcasting false identity or position data",
                                 "A radio malfunction", "Changing crew"],
                     "answer": 1, "why": "Spoofing sends false information, so AIS data must itself be verified."},
                    {"q": "A ship's AIS shows a 9-day gap. How should you report it?",
                     "options": ["As proof of smuggling", "As a gap, with possible innocent explanations and any other evidence",
                                 "Not at all", "As a crash"],
                     "answer": 1, "why": "Gaps can come from coverage or equipment faults. State facts, then assess."}
                ]
            },
            {
                "id": "m10l3", "title": "Transport clues in photos and video", "minutes": 7,
                "summary": "Trains, buses, number plates and road markings as location clues, used without identifying private owners.",
                "body": [
                    "Vehicles are great geolocation clues. **Number plate formats** differ by country and region (colours, letters, the EU strip with a country code). **Public transport** is even better: bus liveries, route numbers, tram types and train operators are usually unique to one city or region and documented by enthusiasts online.",
                    "Road furniture helps too: which side of the road traffic drives on, road-marking colours (yellow centre lines in North America, white in most of Europe), bollard and sign designs, and the language of road signs.",
                    "There's a clear line: use a plate's **format** to narrow down a country; don't try to identify a private owner from a plate number. In the US, the Driver's Privacy Protection Act restricts access to motor-vehicle records to listed permitted purposes, and many other countries restrict registration data in similar ways. Investigators with a lawful purpose go through the proper channels, not lookup sites of doubtful origin.",
                    "Timetables can also help with chronolocation: if a particular bus route only runs on weekdays, or a train type entered service in 2024, that brackets the date."
                ],
                "steps": [
                    "Note which side of the road traffic is on and the road-marking colours.",
                    "Note plate formats and colours (not individual numbers).",
                    "Identify bus or tram liveries and route numbers, and search them with the city.",
                    "Check timetables or service dates to bracket when the image could be from."
                ],
                "tools": ["streetview", "mapillary", "overpass"],
                "field_note": "Enthusiast sites for buses and trains are some of the best-documented databases on the internet.",
                "example": {
                    "title": "Placing a video by its tram",
                    "steps": [
                        "A short clip shows a street with a red and cream tram, route number 22, and traffic on the right.",
                        "Plates on parked cars have a blue EU strip with the letters 'CZ'.",
                        "Search: 'red cream tram route 22 Czech': Prague's tram network runs a route 22, and fan sites show the tram model.",
                        "You open street-level imagery along route 22 and match the shopfronts at one stop.",
                        "The tram model entered service only on that line after a certain year, giving you an earliest possible date."
                    ],
                    "result": "Location matched to one stop, plus an 'earliest date' from the tram type. No private plate was looked up."
                },
                "mistakes": [
                    "Using sketchy plate-lookup sites to identify private owners.",
                    "Forgetting that liveries change: check the date range of a design.",
                    "Assuming one country from a plate on a car that could be visiting."
                ],
                "sources": [
                    ["US Driver's Privacy Protection Act, 18 U.S.C. 2721", "https://www.law.cornell.edu/uscode/text/18/2721"]
                ],
                "quiz": [
                    {"q": "How should a number plate be used in geolocation?",
                     "options": ["Look up the owner's name online", "Use its format and colours to narrow down the country or region",
                                 "Post it on social media", "Ignore it"],
                     "answer": 1, "why": "Formats narrow location. Identifying private owners is restricted by laws like the DPPA."},
                    {"q": "Why are buses and trams such useful clues?",
                     "options": ["They're always new", "Liveries and route numbers are usually specific to one city and well documented",
                                 "They have GPS stickers", "They're the same everywhere"],
                     "answer": 1, "why": "Public transport designs are local and enthusiasts document them carefully."},
                    {"q": "Yellow centre lines on a road suggest...",
                     "options": ["Most of Europe", "North America (among a few other places)", "Japan only", "Nothing"],
                     "answer": 1, "why": "North America uses yellow to separate opposing traffic; most of Europe uses white."},
                    {"q": "A train type in the video entered service in 2024. What does that tell you?",
                     "options": ["The video is from 2024 exactly", "The video can't be from before 2024",
                                 "The video is from after 2030", "Nothing"],
                     "answer": 1, "why": "Service dates give an earliest possible date, a classic chronolocation bracket."}
                ]
            }
        ]
    },
    {
        "id": "m11", "num": 11, "title": "Thinking Like an Analyst", "tag": "Analysis", "icon": "bulb",
        "blurb": "The biases that wreck investigations, testing competing explanations, and saying exactly how sure you are.",
        "lessons": [
            {
                "id": "m11l1", "title": "Biases that wreck investigations", "minutes": 7,
                "summary": "Confirmation bias, anchoring, mirror-imaging and the habits that keep you honest.",
                "body": [
                    "The biggest risk in an investigation is usually not a missing tool. It's the investigator's own brain. **Confirmation bias** makes you notice evidence that fits your theory and explain away evidence that doesn't. **Anchoring** makes the first idea stick, even after better information arrives.",
                    "Others to know: **mirror-imaging** (assuming the subject thinks and acts like you would), **availability** (giving too much weight to what's vivid or recent), and **satisficing** (stopping at the first explanation that seems good enough). The client's framing is a bias too: 'prove my business partner is stealing' invites you to look only for theft.",
                    "Former CIA analyst Richards Heuer's *Psychology of Intelligence Analysis* makes the point bluntly: knowing about biases doesn't make you immune. You need **habits and structures** that force you to consider other explanations.",
                    "Practical habits: write your initial theory down so you can see if you're only collecting for it; actively hunt for evidence that would prove you wrong; ask a colleague to argue the other side; and keep facts separate from interpretations in your notes."
                ],
                "steps": [
                    "Write down your first theory and what evidence would disprove it.",
                    "Search for the disproving evidence as hard as for the supporting kind.",
                    "Restate the client's question neutrally.",
                    "Before reporting, ask someone to argue the opposite conclusion."
                ],
                "tools": ["bellingcat"],
                "field_note": "If every piece of evidence fits your theory, you've probably stopped looking at the ones that don't.",
                "example": {
                    "title": "The 'obvious' leaker",
                    "steps": [
                        "A fictional firm's client list leaked. The owner is sure it was a former employee, *Tom*, who left angry.",
                        "Neutral question: *How did the client list get out?* (not 'prove Tom did it').",
                        "Possible explanations: Tom; another staff member; a hacked shared drive; a supplier with access; the list was assembled from public sources.",
                        "Disproving evidence: the leaked file includes clients added two weeks after Tom left. He couldn't have had that version.",
                        "Shared drive logs show a public sharing link created by a supplier's account."
                    ],
                    "result": "Not Tom. A neutral question and a search for disproving evidence prevented a false accusation."
                },
                "mistakes": [
                    "Accepting the client's theory as the question.",
                    "Stopping at the first explanation that fits.",
                    "Believing that knowing about biases is enough to avoid them."
                ],
                "sources": [
                    ["Richards J. Heuer Jr., Psychology of Intelligence Analysis (CIA Center for the Study of Intelligence)", "https://www.cia.gov/resources/csi/books-monographs/psychology-of-intelligence-analysis-2/"]
                ],
                "quiz": [
                    {"q": "What is confirmation bias?",
                     "options": ["Confirming appointments", "Favouring evidence that supports what you already believe",
                                 "Checking facts twice", "Getting a second source"],
                     "answer": 1, "why": "It leads you to notice supporting evidence and discount the rest."},
                    {"q": "A client asks you to 'prove my partner is stealing'. Best reframe?",
                     "options": ["Prove it as asked", "What happened to the missing money?", "Find the partner's address", "Look for affairs"],
                     "answer": 1, "why": "A neutral question keeps every explanation on the table."},
                    {"q": "Anchoring means...",
                     "options": ["Working from a boat", "Sticking too closely to the first idea or number you encountered",
                                 "Citing sources", "Saving your work"],
                     "answer": 1, "why": "First impressions stick even when better information arrives."},
                    {"q": "Which habit best counters bias?",
                     "options": ["Working faster", "Actively searching for evidence that would prove your theory wrong",
                                 "Using more tools", "Trusting your instinct"],
                     "answer": 1, "why": "Hunting for disconfirming evidence is the most reliable structural check."}
                ]
            },
            {
                "id": "m11l2", "title": "Analysis of competing hypotheses (ACH)", "minutes": 9,
                "summary": "A simple matrix that tests every explanation against every piece of evidence, and focuses on what rules things out.",
                "body": [
                    "**Analysis of Competing Hypotheses (ACH)**, developed by Richards Heuer, is a structured way to avoid picking a favourite too early. Instead of asking 'what supports my theory?', you ask 'which explanation has the **least evidence against** it?'",
                    "The steps: list every reasonable hypothesis (including boring ones). List the significant evidence and arguments. Build a matrix: hypotheses across the top, evidence down the side. Mark each cell: consistent, inconsistent, or not applicable. Then focus on **inconsistency**: evidence that fits every hypothesis is useless for deciding between them, however convincing it feels.",
                    "Next, check how much your conclusion depends on a few critical items (what if that one source is wrong?), report the relative likelihood of all the hypotheses, not just the winner, and name the future developments that would change your mind.",
                    "ACH doesn't need software: a table in a notebook works. Its value is that it makes your reasoning visible, so a client, supervisor or court can see why you rejected the alternatives."
                ],
                "steps": [
                    "List all reasonable hypotheses, including innocent ones.",
                    "List the key evidence.",
                    "Mark each evidence item as consistent or inconsistent with each hypothesis.",
                    "Drop evidence that fits everything; favour the hypothesis with the least inconsistency.",
                    "Test sensitivity: which single items, if wrong, would flip the result?"
                ],
                "tools": ["bellingcat"],
                "field_note": "Evidence that fits every explanation feels strong and proves nothing.",
                "example": {
                    "title": "Why did the delivery van go missing?",
                    "steps": [
                        "Hypotheses: H1 stolen by a stranger; H2 the driver sold it; H3 towed by the city; H4 the company's own repo after a missed lease payment.",
                        "Evidence: E1 the van disappeared overnight from a no-parking zone; E2 no broken glass; E3 the lease payments are up to date; E4 the city's tow-lot search lists the plate.",
                        "Matrix: E2 (no glass) is consistent with H2, H3 and H4 and inconsistent only with a smash-and-grab version of H1. E3 is inconsistent with H4. E4 is consistent only with H3.",
                        "E1 (it vanished overnight) fits all four: it doesn't help you choose.",
                        "Sensitivity: the result rests on E4. You confirm it by calling the tow lot as the owner's representative."
                    ],
                    "result": "H3, towed. The matrix pushed you to the one item that ruled things out instead of the dramatic theories."
                },
                "mistakes": [
                    "Leaving out boring hypotheses (towed, misfiled, a simple mistake).",
                    "Counting supporting evidence instead of looking for inconsistencies.",
                    "Not testing what happens if one key source is wrong."
                ],
                "sources": [
                    ["Heuer, Psychology of Intelligence Analysis, chapter 8: Analysis of Competing Hypotheses", "https://www.cia.gov/resources/csi/books-monographs/psychology-of-intelligence-analysis-2/"]
                ],
                "quiz": [
                    {"q": "In ACH, which evidence helps you decide between hypotheses?",
                     "options": ["Evidence consistent with all of them", "Evidence inconsistent with some of them",
                                 "The most dramatic evidence", "Evidence from the client"],
                     "answer": 1, "why": "Diagnostic evidence rules hypotheses out; evidence that fits everything doesn't discriminate."},
                    {"q": "ACH favours the hypothesis with...",
                     "options": ["The most supporting evidence", "The least evidence against it", "The client's preference", "The fewest words"],
                     "answer": 1, "why": "Heuer's method focuses on disproving, because supporting evidence is easy to find for many theories."},
                    {"q": "Why include 'boring' hypotheses?",
                     "options": ["To fill the table", "Because simple explanations are often right and must be ruled out",
                                 "To impress the client", "It's required by law"],
                     "answer": 1, "why": "Mundane explanations are common. Leaving them out biases the result."},
                    {"q": "What is a sensitivity check in ACH?",
                     "options": ["Checking your feelings", "Asking how the conclusion changes if a key piece of evidence is wrong",
                                 "Measuring screen brightness", "Re-reading the brief"],
                     "answer": 1, "why": "If the result rests on one item, verify that item before you rely on the conclusion."}
                ]
            },
            {
                "id": "m11l3", "title": "Saying how sure you are", "minutes": 7,
                "summary": "Words of estimative probability, confidence levels and why 'possibly' is a dangerous word.",
                "body": [
                    "Clients act on your words, so vague words are dangerous. Studies of readers show that phrases like 'possibly' or 'there's a chance' are read anywhere from near-impossible to more-likely-than-not. Intelligence agencies tackled this by tying words to **probability ranges**.",
                    "The US Intelligence Community's analytic standards (ICD 203) use a seven-step scale: *almost no chance* (about 1 to 5%), *very unlikely* (5 to 20%), *unlikely* (20 to 45%), *roughly even chance* (45 to 55%), *likely* (55 to 80%), *very likely* (80 to 95%) and *almost certain* (95 to 99%). The UK's Professional Head of Intelligence Assessment publishes a similar 'probability yardstick'. Pick one scale and put it in your report so the reader knows what your words mean.",
                    "**Likelihood** (how probable the event is) is different from **confidence** (how good your evidence and reasoning are). You can have *low confidence* that something is *likely*, for example when it rests on one unverified source. Say both.",
                    "Keep findings and assessments visibly apart. 'The domain was registered on 2 September 2026' is a fact with a source. 'It is very likely that the same person runs all three shops' is an assessment, with the reasons it rests on."
                ],
                "steps": [
                    "Choose a probability scale and include it in the report.",
                    "Use scale words for every assessment, never 'possibly' or 'may'.",
                    "State your confidence (low, moderate, high) and why.",
                    "Label each sentence as a finding or an assessment."
                ],
                "tools": [],
                "field_note": "'Possibly' protects the writer and fails the reader.",
                "example": {
                    "title": "Rewriting a vague conclusion",
                    "steps": [
                        "Draft: *'It's possible the seller may be connected to the earlier scam.'*",
                        "Evidence: same phone number on both listings (from two archived pages), same unusual phrasing, payment to the same account name.",
                        "Rewrite with the scale: *'We assess it is **very likely** (80 to 95%) that the same person or group placed both listings.'*",
                        "Add confidence: *'**Moderate** confidence: the phone number and account name are strong links, but we could not verify who controls the account.'*",
                        "Separate the facts in a numbered list above the assessment, each with its source."
                    ],
                    "result": "The client knows exactly how strong your conclusion is and what it rests on."
                },
                "mistakes": [
                    "Using 'possibly', 'may' or 'could' for important conclusions.",
                    "Mixing up likelihood and confidence.",
                    "Writing assessments as if they were facts."
                ],
                "sources": [
                    ["ODNI: Intelligence Community Directive 203, Analytic Standards", "https://www.dni.gov/files/documents/ICD/ICD-203.pdf"]
                ],
                "quiz": [
                    {"q": "Why tie words like 'likely' to number ranges?",
                     "options": ["It sounds scientific", "Readers interpret vague words very differently; ranges make meaning clear",
                                 "It's shorter", "Courts require numbers"],
                     "answer": 1, "why": "A shared scale stops one reader hearing 20% and another 70% from the same word."},
                    {"q": "On the ICD 203 scale, 'very likely' means roughly...",
                     "options": ["20 to 45%", "45 to 55%", "80 to 95%", "100%"],
                     "answer": 2, "why": "Very likely = about 80 to 95%. Almost certain = 95 to 99%."},
                    {"q": "What's the difference between likelihood and confidence?",
                     "options": ["None", "Likelihood is how probable something is; confidence is how solid your evidence and reasoning are",
                                 "Confidence is always higher", "Likelihood is only for weather"],
                     "answer": 1, "why": "You can judge something likely while having low confidence in the sources."},
                    {"q": "Which sentence is a finding rather than an assessment?",
                     "options": ["The owner is probably hiding assets", "The company was dissolved on 4 March 2025 (registry entry, linked)",
                                 "The director likely knew", "It seems suspicious"],
                     "answer": 1, "why": "A finding is a sourced fact. Assessments interpret findings."}
                ]
            }
        ]
    },
    {
        "id": "m12", "num": 12, "title": "Evidence & Chain of Custody", "tag": "Evidence", "icon": "lock",
        "blurb": "Capture web evidence so it holds up, prove it hasn't changed, and write for a reader who might be a judge.",
        "lessons": [
            {
                "id": "m12l1", "title": "Capturing web evidence properly", "minutes": 8,
                "summary": "Full-page captures, URLs and UTC times, source code and media, and hashing every file.",
                "body": [
                    "A screenshot cropped to the interesting bit is weak evidence. A good capture shows **what** was there, **where** (the full URL), **when** (date and time, ideally in UTC), and **who captured it, how**. The Berkeley Protocol on Digital Open Source Investigations, published by the UN Human Rights Office and UC Berkeley's Human Rights Center, sets out these practices for investigations that may end up in court.",
                    "Capture in layers: a full-page capture with the address bar and clock visible; the page's HTML; any photos or videos in their original quality (download the file, not a screenshot of it); the page in a public archive; and your log entry. Tools like Hunchly capture every page you visit automatically during a session.",
                    "Then **hash** each file: a cryptographic hash such as SHA-256 is a fingerprint of the file's contents. Change one pixel and the hash changes completely. Record the hash when you collect the file, and anyone can later re-calculate it to show the file is unchanged.",
                    "Store originals read-only and work on copies. Never edit, crop or compress the original evidence file; if you need a cropped image for a report, make a copy and say it's a copy."
                ],
                "steps": [
                    "Capture the full page with URL and time visible.",
                    "Save the HTML and download original media files.",
                    "Submit the page to a public archive.",
                    "Calculate a SHA-256 hash of each file and record it in your log.",
                    "Store originals read-only; work on copies."
                ],
                "tools": ["hunchly", "wayback", "archivetoday"],
                "field_note": "Capture first, think second. Pages change while you're still deciding whether they matter.",
                "example": {
                    "title": "Capturing a threatening post for a client's lawyer",
                    "steps": [
                        "A client receives threats from a public account. Their lawyer wants evidence for a protection order.",
                        "You capture the full profile page and each post with the URL and your system clock showing, and note the time in UTC.",
                        "You save each post's permalink and submit it to two public archives.",
                        "You download the attached image in original quality and calculate its SHA-256 hash: `9f2c...e81a` goes in the log beside the file name.",
                        "You copy everything to a read-only evidence folder and give the lawyer a log listing each file, its hash and capture time."
                    ],
                    "result": "If the account deletes everything tomorrow, the lawyer still has dated, verifiable copies and can show they haven't changed."
                },
                "mistakes": [
                    "Cropping screenshots so the URL and date are missing.",
                    "Screenshotting a video instead of saving the file.",
                    "Editing the original file instead of a copy."
                ],
                "sources": [
                    ["Berkeley Protocol on Digital Open Source Investigations (OHCHR and UC Berkeley)", "https://humanrights.berkeley.edu/programs/investigations/berkeley-protocol"]
                ],
                "quiz": [
                    {"q": "What should a good web capture always show?",
                     "options": ["Only the key sentence", "The content, the full URL and the date and time of capture",
                                 "Your face", "The page's ads"],
                     "answer": 1, "why": "What, where and when make a capture checkable."},
                    {"q": "What does a SHA-256 hash let you prove?",
                     "options": ["Who made a file", "That a file hasn't changed since you recorded its hash",
                                 "Where a photo was taken", "That a file is true"],
                     "answer": 1, "why": "Any change to the file changes the hash, so matching hashes show it's unchanged."},
                    {"q": "Why download the original video file instead of screen-recording it?",
                     "options": ["Screen recordings are illegal", "The original keeps its quality and metadata, and can be hashed as collected",
                                 "It's faster to watch", "Screen recordings have no sound"],
                     "answer": 1, "why": "Originals preserve detail and metadata; re-recordings lose both."},
                    {"q": "You need a cropped version for a report. What do you do?",
                     "options": ["Crop the original", "Make a copy, crop that, and label it as a copy",
                                 "Delete the original", "Ask the subject"],
                     "answer": 1, "why": "Originals stay untouched; working copies are labelled."}
                ]
            },
            {
                "id": "m12l2", "title": "Chain of custody and authentication", "minutes": 8,
                "summary": "Documenting every hand an item passes through, and how courts decide digital evidence is what it claims to be.",
                "body": [
                    "**Chain of custody** is the documented history of an item of evidence: who collected it, when, how, where it was stored, and every person who handled or copied it since. Gaps in the chain give the other side room to argue the evidence was altered.",
                    "Courts also need to be satisfied that digital evidence is **authentic**: that it is what you say it is. In US federal courts, Federal Rule of Evidence 901 requires evidence 'sufficient to support a finding that the item is what the proponent claims it is'. Since December 2017, Rule 902(14) lets data copied from a device or file be authenticated by a qualified person's certification of its digital identification, ordinarily a hash value, instead of live testimony. In Canada, section 31.1 of the Canada Evidence Act puts the burden of proving an electronic document's authenticity on the person who wants to use it.",
                    "For you this means: keep a log that someone else could follow. For every item: an ID, description, source URL, capture method and tool, date and time, hash, storage location, and each transfer (to the client, to a lawyer) with date and method.",
                    "Be ready to explain your method in plain words. Investigators can be asked to testify about how they captured something. A clear log makes that easy; a folder of unlabelled screenshots makes it painful."
                ],
                "steps": [
                    "Give each evidence item a unique ID.",
                    "Record source, method, tool, time and hash at collection.",
                    "Log every copy and transfer with date, person and method.",
                    "Re-check hashes before handing evidence over."
                ],
                "tools": ["hunchly"],
                "field_note": "Write your log as if the other side's lawyer will read it. They might.",
                "example": {
                    "title": "Handing evidence to a lawyer",
                    "steps": [
                        "Item E-07: an archived product page, captured 14 Nov 2026 09:12 UTC, PNG plus HTML, SHA-256 recorded at capture.",
                        "Stored in the read-only case folder on an encrypted drive.",
                        "On 20 Nov you re-calculate the hash: it matches.",
                        "You copy the files to an encrypted USB key, log 'E-07 copied to USB for J. Ortiz (client's lawyer), 20 Nov 2026 16:40 UTC'.",
                        "The lawyer signs the transfer sheet and re-checks the hash on receipt."
                    ],
                    "result": "An unbroken, checkable chain from capture to courtroom."
                },
                "mistakes": [
                    "No log of who received copies and when.",
                    "Emailing evidence around until no one knows which copy is the original.",
                    "Being unable to explain your capture method in plain words."
                ],
                "sources": [
                    ["Federal Rule of Evidence 901 (Cornell LII)", "https://www.law.cornell.edu/rules/fre/rule_901"],
                    ["Federal Rule of Evidence 902 (Cornell LII)", "https://www.law.cornell.edu/rules/fre/rule_902"],
                    ["Canada Evidence Act, s. 31.1", "https://laws-lois.justice.gc.ca/eng/acts/c-5/section-31.1.html"]
                ],
                "quiz": [
                    {"q": "What is chain of custody?",
                     "options": ["A list of suspects", "The documented history of who collected, stored and handled an item of evidence",
                                 "A type of padlock", "The order of chapters in a report"],
                     "answer": 1, "why": "It shows the evidence wasn't altered on its way to court."},
                    {"q": "Under US Federal Rule of Evidence 902(14), copied electronic data is ordinarily authenticated by...",
                     "options": ["A notary's stamp", "A qualified person's certification, usually of hash values",
                                 "The judge's opinion", "A screenshot"],
                     "answer": 1, "why": "Since 2017, a certification of digital identification (typically a hash) can replace live testimony."},
                    {"q": "Which belongs in an evidence log entry?",
                     "options": ["Your opinion of the subject", "Item ID, source, method, time, hash, storage and transfers",
                                 "The client's fee", "Rumours"],
                     "answer": 1, "why": "These details let anyone retrace and verify the item's history."},
                    {"q": "Why re-check a hash before handing evidence over?",
                     "options": ["It's tradition", "To confirm the file is still identical to what you collected",
                                 "To compress it", "To change the date"],
                     "answer": 1, "why": "A matching hash shows nothing changed in storage."}
                ]
            },
            {
                "id": "m12l3", "title": "Reports that survive cross-examination", "minutes": 8,
                "summary": "Structure, methodology, reproducibility and neutral language: write for the toughest reader.",
                "body": [
                    "Your report may be read by a client in a hurry, a lawyer looking for holes, and a judge who has never heard of WHOIS. Write for all three: **bottom line first**, then the details that let anyone check you.",
                    "A sturdy structure: summary (BLUF); the question and scope; methodology (sources searched, tools, dates, what you did not search); findings, each with a source, capture reference and grade; assessments with probability words and confidence; limitations; and appendices (evidence log, hashes, captures).",
                    "Make every finding **reproducible**: someone following your steps should reach the same page. Use neutral, precise language: 'the account posted' not 'he bragged'; 'registered on' not 'secretly set up'. Explain jargon in one line the first time.",
                    "Include what you found **against** the client's theory. Leaving it out is the fastest way to lose credibility under cross-examination, and in some settings it can be a serious professional failing."
                ],
                "steps": [
                    "Write the BLUF last, put it first.",
                    "Describe your method so someone else could repeat it.",
                    "Tie every finding to an evidence ID.",
                    "Include contrary findings and limitations.",
                    "Read it once as the other side's lawyer."
                ],
                "tools": [],
                "field_note": "Adjectives are opinions. Let the facts do the work.",
                "example": {
                    "title": "Fixing a weak paragraph",
                    "steps": [
                        "Draft: *'The subject clearly lied about being injured and was caught partying on holiday.'*",
                        "Problems: 'clearly lied' is an opinion, 'partying' is loaded, no sources, no times.",
                        "Rewrite the facts: *'On 5 Oct 2026 at 06:12 (local time) the public account @g.holloway.outdoors posted a photo captioned \"Lisbon here I come\" (E-03, archived capture).'*",
                        "Rewrite the assessment: *'This is inconsistent with the claimant's statement that he was bedridden that week. We assess it is likely he travelled; moderate confidence, as we have not verified the flight.'*",
                        "Add the limitation: *'We did not establish when the photo itself was taken.'*"
                    ],
                    "result": "The same conclusion, now defensible line by line."
                },
                "mistakes": [
                    "Loaded words ('bragged', 'secretly', 'clearly').",
                    "Leaving out evidence that cuts against the client.",
                    "A method section too vague to repeat."
                ],
                "sources": [
                    ["Berkeley Protocol on Digital Open Source Investigations", "https://humanrights.berkeley.edu/programs/investigations/berkeley-protocol"]
                ],
                "quiz": [
                    {"q": "Why include a methodology section?",
                     "options": ["To make the report longer", "So others can repeat your steps and check your findings",
                                 "To list your tools for marketing", "Courts ban it"],
                     "answer": 1, "why": "Reproducibility is what makes OSINT findings trustworthy."},
                    {"q": "Which wording is best for a report?",
                     "options": ["He bragged about his trip", "The account posted a photo captioned 'Lisbon here I come' on 5 Oct 2026",
                                 "He was obviously lying", "He secretly flew away"],
                     "answer": 1, "why": "Neutral, precise, dated and sourced."},
                    {"q": "You found evidence that weakens the client's theory. You should...",
                     "options": ["Leave it out", "Include it and explain its weight",
                                 "Delete it", "Give it to the subject"],
                     "answer": 1, "why": "Omitting contrary evidence destroys credibility and can be unethical."},
                    {"q": "Where does the BLUF go?",
                     "options": ["In the appendix", "At the very start", "After the limitations", "Nowhere"],
                     "answer": 1, "why": "Bottom line up front: the reader gets the answer first."}
                ]
            }
        ]
    },
    {
        "id": "m13", "num": 13, "title": "Due Diligence & Sanctions", "tag": "Diligence", "icon": "database",
        "blurb": "Check a company or partner before money moves: registries, litigation, adverse media, sanctions and real owners.",
        "lessons": [
            {
                "id": "m13l1", "title": "A due-diligence check, start to finish", "minutes": 9,
                "summary": "Identity, registry, people, litigation, adverse media and red flags, in a repeatable order.",
                "body": [
                    "**Due diligence** means checking a company or person before a deal: an investment, a supplier contract, a hire, a partnership. Most checks follow the same order, and doing it in the same order every time is what makes them reliable.",
                    "1) **Identity**: does the company exist as described? Official registry entry, company number, registered address, incorporation date, status, filings. 2) **People**: directors, officers, shareholders; their other companies and history. 3) **Litigation and insolvency**: court records, judgments, bankruptcies, regulator actions. 4) **Sanctions and politically exposed persons** (next lesson). 5) **Adverse media**: news and reputable sources in the relevant languages, using the company name plus words like fraud, lawsuit, investigation, bankrupt. 6) **Footprint**: website age, domain history, reviews, physical address.",
                    "Red flags are signals to explain, not verdicts: very recent incorporation for a 'long-established' firm; a virtual-office address; directors with strings of dissolved companies; mismatches between what the company claims and what filings show; unusual payment routes (pay a third party, pay offshore); and pressure to skip checks.",
                    "Scale the depth to the risk: a small one-off supplier needs a quick identity and sanctions check; a major investment needs every step, in every relevant country."
                ],
                "steps": [
                    "Confirm the legal entity in the official registry.",
                    "List its officers and owners; check their other companies.",
                    "Search courts, insolvency and regulator records.",
                    "Screen sanctions and PEP lists.",
                    "Run adverse-media searches in every relevant language.",
                    "Summarise red flags with explanations requested from the counterparty."
                ],
                "tools": ["opencorporates", "companieshouse", "opensanctions", "gleif"],
                "field_note": "Check the entity you'll actually pay, not the brand on the website.",
                "example": {
                    "title": "Vetting a new supplier",
                    "steps": [
                        "A client wants to pay a 40% advance to *Northwind Textiles Ltd* (fictional) for a large order.",
                        "Registry: Northwind Textiles Ltd exists, but was incorporated 7 months ago, while its website says 'since 1992'.",
                        "People: the sole director also directs *Northwind Textile Group Ltd*, dissolved last year, with an unpaid county court judgment.",
                        "Sanctions screening: no matches for the company or director.",
                        "The invoice asks for payment to a company in another country. You list the red flags and suggest the client asks for explanations and uses staged payments."
                    ],
                    "result": "Not proof of fraud, but three red flags that justify staged payments instead of a 40% advance."
                },
                "mistakes": [
                    "Checking the trading name but not the legal entity being paid.",
                    "Searching adverse media only in English for a foreign company.",
                    "Treating red flags as proof instead of questions."
                ],
                "sources": [
                    ["GLEIF: LEI search", "https://search.gleif.org"],
                    ["OpenCorporates", "https://opencorporates.com"]
                ],
                "quiz": [
                    {"q": "What is the first step of a due-diligence check?",
                     "options": ["Adverse media", "Confirming the legal entity exists in the official registry",
                                 "Calling the CEO", "Checking their social media"],
                     "answer": 1, "why": "Everything else hangs on knowing exactly which legal entity you're dealing with."},
                    {"q": "A website says 'since 1992' but the registry shows incorporation 7 months ago. That is...",
                     "options": ["Proof of fraud", "A red flag that needs an explanation", "Irrelevant", "Normal for all companies"],
                     "answer": 1, "why": "There may be an innocent explanation (a new entity for an old business), so ask, then verify."},
                    {"q": "Why search adverse media in local languages?",
                     "options": ["It's polite", "Local problems are usually reported in local languages first, or only",
                                 "English results are banned", "It's faster"],
                     "answer": 1, "why": "Coverage of a regional firm's troubles often never reaches English-language media."},
                    {"q": "How deep should a due-diligence check go?",
                     "options": ["Always as deep as possible", "In proportion to the risk and size of the deal",
                                 "Never past the website", "Only as deep as the client's budget for gossip"],
                     "answer": 1, "why": "Proportionality: a small purchase needs basics; a major investment needs everything."}
                ]
            },
            {
                "id": "m13l2", "title": "Sanctions and PEP screening", "minutes": 9,
                "summary": "Sanctions lists, the 50 percent rule, fuzzy matching, false positives and politically exposed persons.",
                "body": [
                    "Governments publish **sanctions lists** of people, companies and vessels that others are forbidden to deal with. The US Treasury's OFAC publishes the Specially Designated Nationals (SDN) list; the UK, the EU, Canada, the UN and others have their own. OpenSanctions combines many lists and is free for non-commercial use.",
                    "Lists don't show everything. Under OFAC's **50 Percent Rule**, an entity owned 50% or more, directly or indirectly, in aggregate by one or more blocked persons is itself blocked, **even if it isn't on the list**. That's why ownership research (next lesson) matters. Note that control without 50% ownership doesn't trigger the rule automatically, but is still a red flag. Other regimes have their own ownership and control tests, so check the one that applies.",
                    "Names are messy: transliterations (Mohammed, Muhammad), name orders, aliases. Screening tools use **fuzzy matching**, which creates **false positives**. To clear a match, compare secondary identifiers: date of birth, nationality, passport or registration numbers, addresses. Record how you cleared it.",
                    "**Politically exposed persons (PEPs)** hold prominent public positions (and their close family and associates). Being a PEP is not wrongdoing, but anti-money-laundering rules require extra checks on them. A PEP hit means 'look more carefully', not 'refuse'."
                ],
                "steps": [
                    "Screen the company, its directors, owners and (for shipping) vessels.",
                    "Use official list searches plus an aggregator like OpenSanctions.",
                    "Clear or confirm every potential match with secondary identifiers.",
                    "Check owners for the 50 percent rule.",
                    "Record the date, lists searched and how matches were resolved (lists change daily)."
                ],
                "tools": ["ofacsearch", "opensanctions"],
                "field_note": "A screening is only true on the day you ran it. Always date it.",
                "example": {
                    "title": "Clearing a possible match",
                    "steps": [
                        "You screen a fictional supplier director, *Alexei Morozan*, born 1979.",
                        "The aggregator returns a 92% fuzzy match: *Aleksei Morozan*, a designated person.",
                        "Secondary identifiers: the designated person was born in 1958 and has a different nationality and listed address.",
                        "You record: 'Potential match on [list], cleared: different date of birth (1958 vs 1979) and nationality. Screened 28 Nov 2026.'",
                        "The company's shareholders also screen clean, so no 50 percent issue arises."
                    ],
                    "result": "A false positive, cleared and documented, so the next reviewer doesn't have to redo it."
                },
                "mistakes": [
                    "Screening only the company and not its owners.",
                    "Treating a fuzzy match as a hit without checking identifiers.",
                    "Not recording the date and lists searched."
                ],
                "sources": [
                    ["OFAC: Entities owned by blocked persons (50% Rule) FAQs", "https://ofac.treasury.gov/faqs/topic/1521"],
                    ["OFAC Sanctions List Search", "https://sanctionssearch.ofac.treas.gov"],
                    ["OpenSanctions", "https://www.opensanctions.org"]
                ],
                "quiz": [
                    {"q": "Under OFAC's 50 Percent Rule, a company is blocked if...",
                     "options": ["It's mentioned in the news", "Blocked persons own 50% or more of it, directly or indirectly, in aggregate",
                                 "It trades with any foreign country", "Its CEO is a PEP"],
                     "answer": 1, "why": "Ownership of 50% or more by blocked persons blocks the entity even if it's not listed."},
                    {"q": "A screening tool returns a 90% name match. What next?",
                     "options": ["Refuse the deal", "Compare secondary identifiers like date of birth, nationality and ID numbers",
                                 "Ignore it", "Publish the match"],
                     "answer": 1, "why": "Fuzzy matches create false positives; identifiers confirm or clear them."},
                    {"q": "What is a PEP?",
                     "options": ["A convicted criminal", "Someone in a prominent public position, or their close family and associates",
                                 "A sanctions list", "A type of company"],
                     "answer": 1, "why": "PEP status calls for extra checks; it isn't evidence of wrongdoing."},
                    {"q": "Why date every screening?",
                     "options": ["For billing", "Sanctions lists change often; a result is only true for the day it was run",
                                 "It's decoration", "Lists never change"],
                     "answer": 1, "why": "Designations are added and removed constantly."}
                ]
            },
            {
                "id": "m13l3", "title": "Beneficial ownership: who really owns it", "minutes": 9,
                "summary": "Registers of real owners, how they differ by country (as of November 2026), and tracing layered structures.",
                "body": [
                    "The **beneficial owner** is the real person who ultimately owns or controls a company, as opposed to the names on paper (nominees, holding companies, trusts). Following ownership through the layers is central to due diligence and sanctions work.",
                    "Registers differ a lot (as of November 2026). The **UK** has a public register of *people with significant control* (PSCs: generally more than 25% of shares or votes, or significant influence), and since **18 November 2025** new directors and PSCs must verify their identity with Companies House. In the **EU**, the Court of Justice ruled in November 2022 that unrestricted public access to beneficial-ownership registers breached privacy rights, so access now usually requires a legitimate interest. In the **US**, FinCEN exempted all US-created companies and US persons from beneficial-ownership reporting in March 2025 and made that permanent in a final rule in August 2026; only certain foreign companies still report, and the data was never public anyway.",
                    "Other useful sources: the **Legal Entity Identifier (LEI)** system run by GLEIF, whose public data includes 'who owns whom' parent relationships for many entities; company filings and annual reports; leaked-data databases published by journalists (ICIJ Offshore Leaks, read as leads to verify, never as proof alone); and court records.",
                    "Method: draw the structure as you go (a chain of boxes from the operating company up to people), note the percentage and the source at each link, and stop where the records run out, saying so plainly."
                ],
                "steps": [
                    "Start from the operating company's registry entry and filings.",
                    "Follow each corporate shareholder to its own registry.",
                    "Use LEI parent data and annual reports to fill gaps.",
                    "Draw the chain with percentages and sources at each link.",
                    "State where the trail ends and why."
                ],
                "tools": ["companieshouse", "gleif", "offshoreleaks", "opencorporates"],
                "field_note": "Every arrow on your ownership chart needs a source and a percentage, or a question mark.",
                "example": {
                    "title": "Tracing a three-layer structure",
                    "steps": [
                        "A UK company, *Larchmont Logistics Ltd* (fictional), wants to partner with your client.",
                        "Companies House PSC register: the PSC is *Larchmont Holdings BV*, a Dutch company, owning 100%.",
                        "Dutch register access is restricted, but the BV's LEI record lists its parent as *Kestrel Capital SA* in Luxembourg.",
                        "Kestrel's published annual report names its majority shareholder: a named individual, 70%.",
                        "You screen that person: no sanctions matches. You draw the chain with sources and note that the Luxembourg link relies on a self-published report."
                    ],
                    "result": "A traced chain to a person, with one link flagged as lower-confidence, which is exactly what the client needs to know."
                },
                "mistakes": [
                    "Stopping at the first holding company.",
                    "Treating leaked data as proof without verifying it.",
                    "Assuming every country has a public ownership register."
                ],
                "sources": [
                    ["GOV.UK: Companies House identity verification from 18 November 2025", "https://www.gov.uk/government/news/companies-house-confirms-identity-verification-rollout-from-18-november-2025"],
                    ["FinCEN: interim final rule removing BOI reporting for US companies (March 2025)", "https://www.fincen.gov/news/news-releases/fincen-removes-beneficial-ownership-reporting-requirements-us-companies-and-us"],
                    ["Federal Register: BOI reporting revision, 26 March 2025", "https://www.govinfo.gov/content/pkg/FR-2025-03-26/html/2025-05199.htm"]
                ],
                "quiz": [
                    {"q": "What is a beneficial owner?",
                     "options": ["The company's bank", "The real person who ultimately owns or controls the company",
                                 "Any shareholder", "The registered agent"],
                     "answer": 1, "why": "Beneficial ownership looks through nominees and holding companies to the real people."},
                    {"q": "As of November 2026, which is true of the UK?",
                     "options": ["No ownership register exists", "A public PSC register, with identity verification for new directors and PSCs since 18 November 2025",
                                 "Only the police can see owners", "Owners are never recorded"],
                     "answer": 1, "why": "The PSC register is public, and ID verification became mandatory on 18 November 2025."},
                    {"q": "As of November 2026, US-created companies...",
                     "options": ["Must report beneficial owners to a public register", "Are exempt from FinCEN beneficial-ownership reporting",
                                 "Must publish owners on their website", "Report to the IRS monthly"],
                     "answer": 1, "why": "FinCEN's March 2025 interim rule, made final in August 2026, exempted domestic companies."},
                    {"q": "How should you use leaked offshore data?",
                     "options": ["As proof in your report", "As leads to verify against official records",
                                 "Never mention it", "Sell it"],
                     "answer": 1, "why": "Leaks can be incomplete or out of date. Verify before you rely on them."}
                ]
            }
        ]
    },
    {
        "id": "m14", "num": 14, "title": "Ethics, Safety & Wellbeing", "tag": "Ethics", "icon": "shield",
        "blurb": "Where OSINT becomes doxxing or stalking, how to protect yourself and your clients, and how to stay well doing hard work.",
        "lessons": [
            {
                "id": "m14l1", "title": "Doxxing, stalking and harassment law", "minutes": 9,
                "summary": "How collecting public facts can become a crime, the laws that apply, and how to say no.",
                "body": [
                    "**Doxxing** is gathering and publishing someone's private or identifying information (home address, workplace, family, phone) so others can find or target them. Each piece may be 'public', but **putting them together** creates a new capability to hurt someone. That aggregation harm is why 'it's all public' is never a defence on its own.",
                    "Stalking and harassment laws often cover online conduct. In the US, the federal stalking law (18 U.S.C. 2261A) covers using electronic communications or online services in a course of conduct, with intent to harass, intimidate or place someone under surveillance, that causes or would reasonably be expected to cause substantial emotional distress. Canada's Criminal Code (section 264) makes criminal harassment an offence, including repeatedly watching or following someone. The UK's Protection from Harassment Act 1997 includes stalking offences. States and provinces add their own laws, and some now target doxxing specifically.",
                    "Professional rules matter too: licensed investigators can lose their licence for unlawful methods, and evidence obtained unlawfully can be excluded.",
                    "Your defence is a habit: for every job, write down the purpose, who could be harmed, and whether the depth is proportionate. Decline jobs that are about locating someone who doesn't want to be found without a lawful process, monitoring a partner or ex, or exposing someone to an online mob. Never publish personal details of private individuals."
                ],
                "steps": [
                    "Write the purpose of the job and the lawful basis for it.",
                    "Ask who could be harmed if the client misused what you find.",
                    "Collect only what the question needs.",
                    "Decline or escalate requests that look like locating, monitoring or exposing a private person."
                ],
                "tools": ["osintframework"],
                "field_note": "The question isn't 'can I find this?' It's 'what happens to this person if I hand it over?'",
                "example": {
                    "title": "A request that turns out to be stalking",
                    "steps": [
                        "A client wants 'background' on a woman who left a negative review of his restaurant: her workplace, her home area and her partner.",
                        "Purpose check: there's no legal claim; the review is within her rights. The information requested is about where to find her.",
                        "Harm check: compiling her workplace, home area and relationships creates exactly the profile someone would need to confront or harass her.",
                        "You decline, explain why in writing, and suggest the lawful route: responding publicly to the review or using the platform's dispute process.",
                        "You log the request and your refusal."
                    ],
                    "result": "No information is collected. You protected her, the client from himself, and your licence."
                },
                "mistakes": [
                    "Believing 'public' means 'harmless'.",
                    "Taking jobs whose real purpose is to locate, watch or expose someone.",
                    "Publishing a private person's details in a report shared widely."
                ],
                "sources": [
                    ["18 U.S.C. 2261A, Stalking (US Code)", "https://www.law.cornell.edu/uscode/text/18/2261A"],
                    ["Criminal Code of Canada, s. 264 Criminal harassment", "https://laws-lois.justice.gc.ca/eng/acts/c-46/section-264.html"],
                    ["UK Protection from Harassment Act 1997", "https://www.legislation.gov.uk/ukpga/1997/40/contents"]
                ],
                "quiz": [
                    {"q": "Why can collecting only 'public' facts still cause harm?",
                     "options": ["It can't", "Putting scattered facts together can give someone the means to find and target a person",
                                 "Public facts are always false", "Search engines charge for it"],
                     "answer": 1, "why": "Aggregation creates a capability that no single public fact provides."},
                    {"q": "What is doxxing?",
                     "options": ["A file format", "Compiling and publishing someone's identifying details so others can find or target them",
                                 "A search operator", "Archiving a page"],
                     "answer": 1, "why": "Doxxing exposes private individuals to harassment or worse."},
                    {"q": "A client wants the workplace and home area of someone who criticised them online. You...",
                     "options": ["Do it: it's public", "Decline, explain why, and point to lawful routes",
                                 "Do it but charge more", "Give only the workplace"],
                     "answer": 1, "why": "The purpose is to locate a critic, a classic harassment risk."},
                    {"q": "Which can apply to online stalking?",
                     "options": ["Only physical-world laws", "Laws like 18 U.S.C. 2261A, Canada's Criminal Code s. 264 and the UK Protection from Harassment Act",
                                 "No laws apply online", "Only copyright law"],
                     "answer": 1, "why": "Stalking and harassment laws cover online conduct in many jurisdictions."}
                ]
            },
            {
                "id": "m14l2", "title": "Defensive OSINT: auditing your own footprint", "minutes": 8,
                "summary": "Use your skills on yourself (or a consenting client) to find and shrink what others could learn.",
                "body": [
                    "The same techniques that find information can protect people. A **footprint audit** looks at what a stranger could learn about you, or about a client who asked for it, and then reduces it. It's also good OPSEC for investigators, who can become targets themselves.",
                    "Work through it like an investigation, but only with **consent** (yourself, or a client who signed up for it): search your names, usernames, emails and phone numbers; reverse-search your profile photos; check old accounts and forum posts; check breach notices on Have I Been Pwned; look at people-search and data-broker sites; and review what photos reveal (house numbers, car plates, school uniforms, EXIF location).",
                    "Then reduce: tighten privacy settings, delete or lock old accounts, strip location from photos before posting, use separate emails for different purposes, and send removal requests to data brokers. Some laws help: Californians can use the state's **Delete Request and Opt-out Platform (DROP)**, launched on 1 January 2026, to ask every registered data broker to delete their data in one request; brokers have had to process those requests since 1 August 2026 (as of November 2026). Under the GDPR, people in the EU and UK can ask organisations to erase their data in many situations.",
                    "Re-check every few months: brokers re-list people, and new accounts appear."
                ],
                "steps": [
                    "Get consent (or audit yourself).",
                    "Search names, usernames, emails, phone numbers and photos.",
                    "Check breach notices and data-broker listings.",
                    "Fix settings, remove what you can, and file deletion requests.",
                    "Schedule a re-check."
                ],
                "tools": ["hibp", "whatsmyname", "googlelens", "exiftool"],
                "field_note": "Audit yourself before your next big case. Subjects sometimes look back.",
                "example": {
                    "title": "A footprint audit for a nurse receiving threats",
                    "steps": [
                        "A nurse (fictional client) is being harassed by a former patient's relative and asks, in writing, for an audit of herself.",
                        "Searches find: an old running-club results page with her full name and town, a public photo showing her house number, and two people-search listings with her address.",
                        "Her email appears in one old breach notice: she changes that password and turns on two-factor authentication.",
                        "Actions: she asks the running club to remove her name, deletes the photo, and files removal requests with both people-search sites.",
                        "You give her a checklist to repeat in three months and suggest she discuss the threats with the police."
                    ],
                    "result": "Her address no longer appears in the top results for her name, and she knows how to keep it that way."
                },
                "mistakes": [
                    "Auditing someone without their consent (that's just surveillance).",
                    "Forgetting photos: house numbers and car plates in the background.",
                    "Doing it once and never re-checking."
                ],
                "sources": [
                    ["California Privacy Protection Agency: DROP", "https://cppa.ca.gov/data_brokers"],
                    ["Have I Been Pwned", "https://haveibeenpwned.com"]
                ],
                "quiz": [
                    {"q": "What must you have before auditing someone else's footprint?",
                     "options": ["Their password", "Their informed consent", "A police badge", "Nothing"],
                     "answer": 1, "why": "Without consent, a 'footprint audit' of someone else is surveillance."},
                    {"q": "Which detail in a photo can reveal a home address?",
                     "options": ["The sky", "A visible house number or street sign", "The photo's colours", "The caption font"],
                     "answer": 1, "why": "Backgrounds leak locations: house numbers, plates, school badges."},
                    {"q": "As of November 2026, what does California's DROP let residents do?",
                     "options": ["Delete their social media", "Ask every registered data broker to delete their data in one request",
                                 "Block search engines", "Get a new identity"],
                     "answer": 1, "why": "DROP opened on 1 January 2026; brokers must process requests from 1 August 2026."},
                    {"q": "Why re-check a footprint every few months?",
                     "options": ["Laws require it", "Data brokers re-list people and new information appears",
                                 "Search engines forget", "It's not needed"],
                     "answer": 1, "why": "Removal isn't permanent; regular checks keep the footprint small."}
                ]
            },
            {
                "id": "m14l3", "title": "Looking after yourself: hard content and vicarious trauma", "minutes": 7,
                "summary": "Why disturbing material affects investigators, and practical habits that reduce the harm.",
                "body": [
                    "Investigators sometimes see disturbing material: violence, abuse, the aftermath of disasters, cruel messages to victims. Repeated exposure can cause **vicarious trauma**: psychological effects from engaging with other people's trauma through your work. It's common, it's not weakness, and it builds up over time.",
                    "The Berkeley Protocol treats investigators' psychosocial safety as part of good practice, and organisations such as Bellingcat (which has worked with the Dart Center for Journalism and Trauma) publish practical guidance. Common advice: make viewing graphic material a **deliberate choice**; turn off autoplay; watch with sound off first, since audio is often the most distressing part; use a smaller window or blur tools; take regular breaks; avoid this work late at night; and don't do it alone. Talk about it with colleagues.",
                    "Watch for signs: trouble sleeping, intrusive images, irritability, numbness, avoiding the work. If they persist, talk to a professional.",
                    "If you lead others, label graphic material in shared files so nobody stumbles on it, rotate tasks, and make it normal to step away."
                ],
                "steps": [
                    "Turn off autoplay and preview images in a small window.",
                    "Watch distressing video with sound off first.",
                    "Label graphic files in shared folders.",
                    "Take breaks, avoid late-night viewing, and talk with someone.",
                    "Notice warning signs and seek help if they persist."
                ],
                "tools": ["bellingcat"],
                "field_note": "You can't help anyone if you burn out. Breaks are part of the method.",
                "example": {
                    "title": "Setting up a safer workflow for a hard case",
                    "steps": [
                        "A volunteer search-party team expects to review posts that may include graphic images.",
                        "Before starting: autoplay off, a browser blur extension on, and images opened only when needed.",
                        "Files that contain graphic material get a 'GRAPHIC' prefix so teammates choose when to open them.",
                        "The team works in pairs, takes a break every 45 minutes and stops by 22:00.",
                        "A short check-in at the end of the session: what was hard, and who needs a lighter task tomorrow."
                    ],
                    "result": "The same work gets done, with less unplanned exposure and a team that keeps going."
                },
                "mistakes": [
                    "Treating distress as something to push through alone.",
                    "Leaving graphic files unlabelled in shared folders.",
                    "Working on disturbing material late at night."
                ],
                "sources": [
                    ["Bellingcat: How to maintain mental hygiene as an open source researcher", "https://www.bellingcat.com/resources/2022/11/23/how-to-maintain-mental-hygiene-as-an-open-source-researcher/"],
                    ["Berkeley Protocol on Digital Open Source Investigations", "https://humanrights.berkeley.edu/programs/investigations/berkeley-protocol"]
                ],
                "quiz": [
                    {"q": "What is vicarious trauma?",
                     "options": ["A fake injury", "Psychological effects from repeatedly engaging with others' trauma through your work",
                                 "A type of evidence", "A legal defence"],
                     "answer": 1, "why": "It builds up from exposure to traumatic material and is common among investigators."},
                    {"q": "Why watch distressing video with the sound off first?",
                     "options": ["To save data", "Audio is often the most distressing part, and you can still assess the visuals",
                                 "Sound is illegal", "Videos have no useful audio"],
                     "answer": 1, "why": "Reducing sensory load cuts the impact while you work out what matters."},
                    {"q": "Which is a good team habit?",
                     "options": ["Hiding graphic files among normal ones", "Labelling graphic files so people choose when to open them",
                                 "Working through the night", "Never discussing the work"],
                     "answer": 1, "why": "Clear labels prevent unplanned exposure."},
                    {"q": "Signs like trouble sleeping and intrusive images persist for weeks. You should...",
                     "options": ["Ignore them", "Talk to a professional and adjust your workload",
                                 "Work harder", "Quit investigating forever"],
                     "answer": 1, "why": "Persistent symptoms deserve professional support; they're treatable."}
                ]
            }
        ]
    },
]
