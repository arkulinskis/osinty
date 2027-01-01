"""What lifetime access means in THIS app (Lifetime.py is the same in every app; this file is the app's own).

    APP_NAME   shown on the offer and on the Stripe receipt
    FREE       what everyone gets (shown on the offer, so people see what they keep)
    PAID       what the one-time price unlocks (shown on the offer); keep each line short
    PRICE      the one-time price in US dollars
    CAPS       fair-use limits for lifetime buyers per month, e.g. {"scans": 20} (check with Lifetime.within_cap)
    FREE_CAPS  the same limits for free users, e.g. {"scans": 3}
Only instructors pay, once. Students never do, and learning alone stays free.
"""
APP_NAME = "Osinty"
FREE = [
    "The whole Academy, every case, the season and the drills",
    "One class with up to 5 students",
    "Writing your own case and trying it yourself",
]
PAID = [
    "159 recordings: the course read aloud, 5 hours",
    "Up to 20 classes with 60 students each",
    "Set the cases you wrote as class work",
    "Your students never pay",
]
PRICE = 49
CAPS = {}
FREE_CAPS = {}
