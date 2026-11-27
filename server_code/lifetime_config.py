"""What lifetime access means in THIS app (Lifetime.py is the same in every app; this file is the app's own).

    APP_NAME   shown on the offer and on the Stripe receipt
    FREE       what everyone gets (shown on the offer, so people see what they keep)
    PAID       what $34 unlocks (shown on the offer); keep each line short
    CAPS       fair-use limits for lifetime buyers per month, e.g. {"scans": 20} (check with Lifetime.within_cap)
    FREE_CAPS  the same limits for free users, e.g. {"scans": 3}
Written by tools/lifetime_rollout.py from APP_MAKER/money/lifetime/plan.json; edit freely afterwards.
"""
APP_NAME = "Osinty"
FREE = [
    "Case files 1 to 3",
    "Academy module 1 (the investigator's mindset)",
    "One investigation of your own in the Casebook, plus the training file",
    "The Client Chair, ranks, badges and the Bureau",
]
PAID = [
    "Every case file, and new ones as they come out",
    "All eight Academy modules",
    "The full casebook: as many investigations as you need",
    "The Field Kit: six gadgets and the tool library",
]
CAPS = {}
FREE_CAPS = {}
