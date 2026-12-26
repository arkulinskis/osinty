# Osinty

Osinty is an OSINT academy styled like a private eye's office. It teaches open-source intelligence (OSINT)
the way private investigators use it: 42 lessons in 14 modules, each with a worked example and a quiz, 8 interactive
fictional case files worked in a
simulated search terminal, a private casebook with a corkboard, and a field kit of gadgets and real tools.
For anyone curious about investigation work, from hobbyists to people heading for a PI licence.
Built on [Anvil](https://anvil.works).

- **App repo:** github.com/arkulinskis/osinty (branch `master`). Anvil pulls `master`.
- **Live:** https://osinty.yourupskill.com

## What it does

**For everyone:** a noir landing page (the 3D evidence board with an example to take apart, what is open without an
account, the 14 modules, classes, the code of conduct, FAQ), sign-up with email and password or Google, feedback through Prepsto ("Submit feedback" in the footer and menu opens its panel), and the
Privacy & Terms page (footer link, `#legal`).

**Open without an account (since 2026-12-26):**
- **Newsroom** (`#newsroom/<id>`): three invented viral claims against a deadline; every check costs minutes; publish, correct or hold.
- **Verify the picture** (`#pictures`): three drawn pictures a day (shadow, signs, weather) and endless practice. `Pictures.py` draws them; the sun is computed.
- **Protect yourself** (`#protect`): help for someone being stalked first, then the traces a researcher leaves, own exposure and a quiz. It never explains how to find anybody.
- **French** (`#fr`): three cases and a law module for Quebec, written in French. The page says what is not in French.

**Classes and own cases:**
- **Class** (`#class`): students join by code under a name they choose. The console (`#class/<id>`) shows students by tasks, live; one student's board, decisions,
  trail and report with four marks on the reasoning. `Classroom.py`. Free: one class of 5. Instructor licence ($49 once, `lifetime_config.py`): 20 classes of 60 + own cases.
- **Build a case** (`#studio`): fictional by rule, a map of the way to every clue, private to the author's classes, report button, removal in `#admin/cases`. No public gallery.

**In every case:** a law and ethics decision before some methods (`gates_content.py`), an evidence board in 3D (`os-nd.js`, `evidence.py`), a report
writer, thinking traps (`cases_bias.py`), a case of the month until March 2027 (`cases_season.py`). Answers, solutions and the season's future cases never reach the browser.

**For agents (members):**
- **The Office** (`#home`): rank shield + XP bar, streak, the daily briefing memo (a tip a day; "sign" it for +5 XP once
  a day), next lesson, open case file, casebook count, 13 commendations (badges), the Bureau leaderboard, bulletins from HQ.
- **Academy** (`#academy`, `#academy/<lesson>`): 14 modules x 3 lessons = 42 lessons (mindset and law, search, people
  and records, SOCMINT, images and video, geolocation, companies and domains, going pro, and since 2026-11-28:
  verification and disinformation, planes and ships, thinking like an analyst, evidence and chain of custody, due
  diligence and sanctions, ethics/safety/wellbeing). Each lesson: briefing, a step-by-step **worked example**, field
  steps, tool links, a field note and a quiz graded on the server (4 questions each, 168 in all; two thirds passes:
  30 XP, perfect +10, retakes earn the difference). Modules 9-14 also list **common mistakes** and **sources and further
  reading** (source-checked; date-sensitive rules marked "as of November 2026"). 29 daily-briefing tips.
- **Case files** (`#cases`, `#cases/<id>`): 8 fictional investigations (lost cat, romance scam, fake shop network,
  insurance alibi, skip trace, missing-person search party, a viral flood-photo hoax pushed by a fake network (#7,
  verification), and a renamed tanker owned by a sanctioned company (#8, due diligence and the 50 percent rule)). The terminal searches six sources (web, social, records,
  WHOIS, TimeVault archive, image lab); rare clues only turn up once an earlier document revealed them (pivots).
  Clicking `code` text or an exhibit copies it into the search box. Pin evidence, keep a notebook, answer free-text
  questions; hints cost 8 points, wrong answers 4; XP = case XP x score, once. A debrief explains what a pro does next.
  Restart/replay keeps XP and the best score.
  **Case file #1 needs no account** (the training run): guests solve "The Cat on Maple Street" at `#cases/c1`, stamped
  "Training run: not saved"; their run stays in the browser and the server re-checks it on every call (answers never
  reach the browser). Signing up or in banks it (case closed + XP, once). Every other case still needs an account.
- **The client chair** (`#chair`, open to everyone): three fictional clients a day, the same for everyone (30 in the
  rotation, no repeats for ten days). Take the job, take it with conditions, or show them the door; HQ rules with the
  reason, what other agents chose (from 5 votes) and a lesson link. Copy a one-line result to share; streaks (guests in
  the browser); members +10 XP once a day. Linked from the landing hero, the office and lesson 1.2.
- **Casebook** (`#casebook`, `#casebook/<id>/<board|leads|checklist|report>`): private investigations with leads
  (13 kinds, source, date, Admiralty grade A1-F6), a draggable corkboard with red strings, an intelligence-cycle and
  ethics checklist, and a printable report (BLUF, scope, findings by kind, connections, timeline, checks).
  "Add the training file" creates a finished sample board.
- **Field Kit** (`#kit`, `#kit/<gadget>`): 6 gadgets (Dork Builder, Username Permutator, Email Permutator, EXIF Reader
  that reads photos in the browser only, ID & time decoder for X/Discord snowflakes and Unix times, Admiralty Source
  Grader) and a library of 48 real tools with tips, category filter, search and starring. Every card shows when it
  was last checked and a Paywalled / Unmaintained / Frozen stamp where it applies (EO Browser replaced by Copernicus
  Browser, Maigret added, Nov 2026; Content Credentials Verify, OFAC Sanctions List Search, GLEIF, VesselFinder,
  Global Fishing Watch, ADS-B Exchange and Google Fact Check Explorer added 2026-11-28).
- **Dossier** (`#profile`): rank ladder, stats, commendations, "stay in the shadows" (hide from the leaderboard),
  agent name, theme, password reset.
- Ranks by XP: Rookie 0, Gumshoe 120, Operative 320, Field Agent 600, Detective 950, Senior Investigator 1400,
  Master Sleuth 1850. Promotions show a "Promoted" card; XP gains slam a stamp; new badges toast.

**For admins** (`#admin`; your admin email (App Secret `admin_emails`) becomes an admin on first sign-in):
- **Feedback inbox:** New / Read / Done, private notes.
- **Users:** search, make admin, disable an account.
- **Training:** passes per lesson, starts/solves/average score and hints per case, and **Check tool links** (pings every
  Field Kit tool; problems show on the cards).
- **Bulletins:** post notes (note / new / alert) shown in every agent's office; delete them.
- **Demo data:** 8 demo agents with progress and solved cases (they fill the leaderboard) and 3 bulletins; remove or reload it.

## Setting it up in Anvil (once)

1. In the Anvil editor: **Create app → Clone from GitHub**, and paste `https://github.com/arkulinskis/osinty`.
2. **Users** service: email + password and "Continue with Google", sign-up allowed (already set in `anvil.yaml`; check it).
3. Open the app in the editor. If it shows a **Schema Mismatch** alert, choose **"The schema of the source code is correct"** so Anvil creates the tables.
4. **Run** it and sign up with **your admin email** (App Secret `admin_emails`) straight away (that account becomes the admin).
5. **Publish** (Publish → public URL, or your own domain).

<!-- libraries:start -->
## Libraries and outside services

What this project uses besides its own code. Generated by `APP_MAKER/tools/libraries.py`; to change it, edit `APP_MAKER/libraries/catalog.py` and re-run the script.

| Name | How it gets in | Used here for |
|---|---|---|
| [Arkvital music library (ArkMusic)](https://arkvital-media.addanapp.workers.dev) | Outside web service | Background music: the user's licensed Audiio tracks, streamed from our own Cloudflare R2 bucket by a small shared player. |
| [YouTube embeds](https://developers.google.com/youtube/player_parameters) | Outside web service | Plays a YouTube video inside the page (the privacy-friendlier youtube-nocookie address). |
| [Google Fonts](https://fonts.google.com) | Loaded from a CDN | IBM Plex Mono, IBM Plex Sans, Special Elite |

**Built into the browser:** Web Audio API, localStorage, Clipboard, File downloads (Blob).

**Anvil platform:** Anvil, Anvil Data Tables, Anvil Email, Anvil JS bridge (anvil.js), Anvil Secrets, Anvil Users, Anvil Google service, Anvil HTTP, Anvil timezones (anvil.tz).

**Build and test tools (not shipped):** axe-core, Node.js, Headless Chrome (DevTools Protocol), PyYAML.

<!-- libraries:end -->

## Working on it

Native Anvil Forms (Nov 2026; the old JavaScript-pages version lives in the `osinty` source folder until this branch is
merged). Read APP_MAP.md first. In short:

```
python tools/check.py                            # Anvil's validator, JS syntax, asset hashes, server tests -> ALL CHECKS PASSED
python -I tools/ui_test.py                       # the app in the Anvil App Server (Docker) + tools/ui/smoke.js, desktop + phone
git push                                         # deploy: Anvil pulls the branch
```

## Project layout

```
anvil.yaml      startup module, db_schema (the tables), services, head_html (fonts, SEO, Prepsto, theme assets)
client_code/    startup.py, router.py (#addresses), state.py, auth.py, legal.py, os_kit.py (Markdown, XP celebrations,
                rank shield), os_data.py (the 41 tools, gadgets, Admiralty tables), gadget_kit.py (gadget logic),
                Layouts/Shell, Pages/*, Items/* (list rows), Dialogs/*, Components/ (Shield, Corkboard, LeadForm), Gadgets/*
server_code/    common.py, Accounts.py, Feedback.py, Admin.py, DemoData.py, legal_server.py, seo_routes.py,
                Agents.py (XP, ranks, badges, office, kit), Academy.py, Cases.py, Casebook.py,
                lessons_content.py + cases_content.py (the curriculum and the case files: content only)
theme/assets/   app.css (tokens + pages + role layer), icons.css (generated), app-kit.js, os-kit.js (engines: corkboard,
                EXIF reader, rank shield, XP stamp), ark-music.js (office radio), legal-kit.js, icons, pictures
tools/          check.py, assets.py, build_icons.py, make_icons.py, ui_test.py + ui/smoke.js, live/drive.mjs, testing/
```
