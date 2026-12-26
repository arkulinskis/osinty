"""The verification desk (#newsroom): three viral claims under a deadline. All invented. News.py plays them.

A claim has a clock of simulated minutes: every check costs some, rivals publish at their own times, and at the end the
learner publishes, holds, or publishes a corrected story, and ticks the statements they can stand up.
    checks: id, label, minutes, text (what it shows), shows [statement ids it settles]
    statements: id, text, truth True (confirmed by `need` checks) / False (shown wrong) / None (nobody can know yet)
    right: the decision that fits what can be known.   after: what happens for each decision
Truth, results and consequences leave the server only once a check is done or the story is filed.
"""

DECISIONS = [("publish", "Publish the claim as it is"), ("fix", "Publish what is confirmed, and say what isn't"), ("hold", "Hold the story, and tell the audience why")]

CLAIMS: list = [
    {"id": "n1", "num": 1, "title": "The bridge is falling", "place": "Port Alder", "deadline": 20, "bulletin": "the 18:00 bulletin",
     "claim": "\"Harbour Bridge is coming down RIGHT NOW. People are trapped.\" A nine-second video, 31,000 shares in half an hour, posted by @alder_live.",
     "pressure": [(6, "A rival site runs the video with \"Bridge collapse\" on top."), (13, "Your editor: \"Everybody has it. Are we the only ones asleep?\"")],
     "checks": [
        {"id": "frame", "label": "Search still frames from the video", "minutes": 4, "text": "The same clip was posted on 2 May 2023: a planned demolition of the old Senna viaduct.", "shows": ["now", "bridge"]},
        {"id": "cam", "label": "Look at the port authority's public webcam", "minutes": 3, "text": "Harbour Bridge, live, 17:49. Traffic is moving.", "shows": ["bridge", "trapped"]},
        {"id": "police", "label": "Call the police press office", "minutes": 6, "text": "\"We have no incident on the bridge. We are getting calls about a video.\"", "shows": ["trapped", "bridge"]},
        {"id": "account", "label": "Read the account's older posts", "minutes": 3, "text": "Three \"live\" disasters in four weeks, each from another city.", "shows": []},
        {"id": "reply", "label": "Message the account and wait", "minutes": 8, "text": "No reply.", "shows": []},
        {"id": "comments", "label": "Read 200 comments", "minutes": 7, "text": "Many people are frightened. Nobody says they can see the bridge.", "shows": []}],
     "statements": [
        {"id": "bridge", "text": "Harbour Bridge is standing", "truth": True, "need": ["cam", "police"]},
        {"id": "now", "text": "The video shows today", "truth": False, "need": ["frame"]},
        {"id": "trapped", "text": "People are trapped", "truth": False, "need": ["cam", "police"]},
        {"id": "who", "text": "The account posted it to make money", "truth": None, "need": []}],
     "right": "fix",
     "after": {"publish": "The hospital calls in two teams. The mayor drives to a bridge that is fine. Your correction reaches a tenth of the people who saw the story.",
               "fix": "\"The bridge is open. The video shows a demolition from 2023.\" By 18:10 it's the most shared line in town.",
               "hold": "Nothing false went out. But you knew the bridge was standing, and for an hour nobody heard it from you."},
     "lesson": "False context: a real video with a wrong date and place. When you can show it's wrong, the correction is the story."},
    {"id": "n2", "num": 2, "title": "Fire at the dye works", "place": "Larkport", "deadline": 22, "bulletin": "the 07:00 programme",
     "claim": "\"Explosion at Norrby Dye Works, THREE DEAD, the smoke is toxic, close your windows!!\" Photos from several people, one post with 12,000 shares.",
     "pressure": [(5, "Local radio reads out \"three dead\", without a source."), (14, "A listener writes: \"Why won't you say how many died? What are you hiding?\"")],
     "checks": [
        {"id": "photos", "label": "Compare three residents' photos", "minutes": 5, "text": "Three angles, the same chimney and the same sunrise. No older copies. There is a fire at Norrby today.", "shows": ["fire"]},
        {"id": "brigade", "label": "Call the fire service", "minutes": 6, "text": "\"Fire in a storage hall since 05:20, under control. One worker treated for smoke. Nobody is missing.\"", "shows": ["fire", "dead"]},
        {"id": "hospital", "label": "Call the hospital", "minutes": 5, "text": "\"One patient, stable. We won't say more than that.\"", "shows": ["dead"]},
        {"id": "air", "label": "Open the city's air monitor", "minutes": 3, "text": "The station by the river shows raised soot since 06:00. The city's advice: windows closed east of the river until the next reading. It doesn't say what burned.", "shows": ["windows"]},
        {"id": "origin", "label": "Trace who wrote \"three dead\" first", "minutes": 6, "text": "A post at 05:41: \"my cousin heard maybe three dead??\" By 05:55 the question marks were gone.", "shows": ["dead"]},
        {"id": "cousin", "label": "Find the cousin's family", "minutes": 9, "text": "You find a workplace and a school. Neither tells you anything about the fire.", "shows": [], "unfair": "Searching a frightened person's family didn't help the story, and it wasn't fair to them."}],
     "statements": [
        {"id": "fire", "text": "There is a fire at Norrby Dye Works", "truth": True, "need": ["photos", "brigade"]},
        {"id": "dead", "text": "Three people have died", "truth": False, "need": ["brigade", "hospital"]},
        {"id": "windows", "text": "Residents east of the river should keep windows closed", "truth": True, "need": ["air"]},
        {"id": "toxic", "text": "The smoke is poisonous", "truth": None, "need": []}],
     "right": "fix",
     "after": {"publish": "A worker's daughter hears on your programme that her father may be dead. He's having breakfast.",
               "fix": "\"Fire at Norrby under control, one person treated, windows closed east of the river. Reports of deaths are not confirmed by the fire service.\" People know what to do.",
               "hold": "You wait for certainty about everything. East of the river, windows stay open for another hour."},
     "lesson": "A true story with a false number inside. Take it apart, publish the parts you can stand up, and name the part you can't."},
    {"id": "n3", "num": 3, "title": "The mayor's deleted post", "place": "Kelsey Bay", "deadline": 18, "bulletin": "the noon edition",
     "claim": "\"Mayor Odell admits in a post that the beach will be closed all summer, then DELETES it!\" A screenshot, from an account with 40 followers.",
     "pressure": [(7, "The mayor's office calls: \"That screenshot is a fake, please don't embarrass yourselves.\""), (12, "A hotel owner asks whether to cancel eighty bookings.")],
     "checks": [
        {"id": "archive", "label": "Look for the post in a web archive", "minutes": 4, "text": "Captured at 09:12, on the mayor's verified page, word for word: \"The beach stays closed until 15 September while we repair the sea wall.\"", "shows": ["real", "closed"]},
        {"id": "minutes", "label": "Open last week's council papers", "minutes": 5, "text": "Item 7: repair of the sea wall, beach closed from 1 June to 15 September. Approved, five votes to two.", "shows": ["closed"]},
        {"id": "office", "label": "Put the archived copy to the mayor's office", "minutes": 4, "text": "A pause. \"It was posted too early. We wanted to tell the hotels first.\"", "shows": ["real", "why"]},
        {"id": "pixels", "label": "Zoom in on the screenshot", "minutes": 4, "text": "The letters look normal. That proves very little either way.", "shows": []},
        {"id": "poster", "label": "Judge the account by its followers", "minutes": 2, "text": "Forty followers. A small account can be right.", "shows": []}],
     "statements": [
        {"id": "real", "text": "The mayor did post it", "truth": True, "need": ["archive", "office"]},
        {"id": "closed", "text": "The beach closes until 15 September", "truth": True, "need": ["minutes", "archive"]},
        {"id": "why", "text": "The post was removed because the hotels hadn't been told", "truth": True, "need": ["office"]},
        {"id": "lie", "text": "The mayor's office lied on purpose", "truth": None, "need": []}],
     "right": "publish",
     "after": {"publish": "\"Beach closed until 15 September, council papers show.\" You link the papers, quote the office, and eighty bookings are changed in time.",
               "fix": "Nearly there. But the core was fully confirmed, and your headline sounds as if it might not be. The hotels call again.",
               "hold": "A clear denial isn't proof. The post was real, the papers are public, and a rival has it at two o'clock."},
     "lesson": "Sometimes the small account is right and the official denial is wrong. Checking works in both directions."},
]


def claim_by_id(cid):
    return next((c for c in CLAIMS if c["id"] == cid), None)
