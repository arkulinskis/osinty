---
name: osinty
description: Context, workflow and recipes for Osinty (folder osinty-forms), the user's Anvil app built as native Anvil Forms (Python + HTML templates, a layout, custom components, RepeatingPanels). An OSINT / private-investigator academy: lessons + quizzes, simulated case files, a corkboard casebook, a field kit. Load this before any feature request, bug fix, restyle, content change or deploy for this app.
---

# Osinty: working on the app

**Read `APP_MAP.md` first**: it lists this app's pages, components, dialogs, server functions, tables and who
calls what, so changes don't need a re-read of the code. Regenerate it after every change
(`python -I APP_MAKER\standard\app_map.py osinty`) and commit it with the change.

**What it is:** an app that teaches open-source intelligence the way private investigators use it. Agents (members)
train in the Academy (14 modules, 42 lessons with worked examples, 168 server-graded quiz questions), work 8 fictional
case files in a simulated search terminal,
keep private investigations in a Casebook (corkboard, Admiralty grades, printable report) and use a Field Kit
(6 in-browser gadgets + 48 real tools). XP, 7 ranks, streaks, 13 badges and a leaderboard ("the Bureau"). Admins see
training stats and post bulletins.

**Where it lives:**
- Folder `C:\Users\arkvi\Documents\CLAUDE\osinty-forms\` = the git clone of **github.com/arkulinskis/osinty**, branch `master`.
  "git" layout: the folder *is* the Anvil app. Anvil pulls master; pushing is the deploy. Live: **https://osinty.yourupskill.com**.
- Converted to native Anvil Forms on branch `forms` from the JavaScript-template version, merged to master
  2026-11-07. The old folder `osinty` (source layout + tools/deploy.py) is retired: its deploy.py refuses
  to run. Its old guide (`osinty\.claude\skills\osinty\SKILL.md`) still holds product recipes and content notes from the JavaScript
  version: read it for product knowledge only, never for file paths or workflow.
- Patterns from `C:\Users\arkvi\Documents\CLAUDE\APP_MAKER\template-forms` (the sections below are the template's; this app's own
  pages and modules are in APP_MAP.md). Anvil's own agent skills describe the same model: `client-forms`,
  `data-models`, `server-code`, `client-modules`, `anvil-yaml` (APP_MAKER/ANVIL_NOTES.md, "Native Anvil Forms").
- **README.md** lists every feature. Keep it up to date.

**What the user wants:** "the design should be like a private eye", deep research, many features, be creative.
Design: noir case files. Light = aged paper `#ece3d0`, paper `#fbf6ea`, manila `#e6d9bc`, ink `#211c17`, oxblood stamp
`#8f1d21`, brass `#a8761f`, red string `#c0262d`, cork `#c9a16f`. Dark = noir night `#121011` / `#1b1819`, ink `#ece4d3`,
neon red `#e5584d`, streetlight amber `#e3b55c`. Header is a dark "office door" bar in both themes. Fonts: Special Elite
(typewriter headings, weight 400 only), IBM Plex Sans (body), IBM Plex Mono (labels, buttons, data). Small radii (4-6px),
rubber stamps (`.os-stamp`), manila folders (`.os-folder` with `data-tab`), polaroids, pushpins, sticky notes, a dark
terminal. Icon: a cream magnifying glass with an eye and a red pupil, brass handle, on `#1d1714`. Claude assumes details and builds; Claude deploys. Mobile-first: every page must fit 390px.

## Workflow for any change

1. `git pull --ff-only` (Anvil commits "Edited ..." when the user changes something in the IDE; read those commits).
2. Edit: a page's template and Python side by side (`client_code/Pages/X/form_template.html` + `__init__.py`).
3. `python tools/check.py` (no -I) -> **ALL CHECKS PASSED**: Anvil's validator (`anvil validate`, type-checks every
   template and Python file against Anvil's API), JS syntax, asset hashes (`tools/assets.py`), server tests.
   Needs the Anvil CLI once: `npm install -g @anvil-works/anvil-cli`.
4. `python -I tools/ui_test.py` (Docker Desktop running) -> **ALL UI TESTS PASSED**: the folder runs as-is in the
   open-source Anvil App Server (container `osinty-dev`) and headless Chrome walks tools/ui/flow.js, phone.js
   (true 390 px, no sideways scroll), admin.js and a11y.js (axe-core WCAG 2.2 AA on every page, light + dark, plus
   keyboard checks). Client edits show on reload; server edits need `--restart`. `--only a11y.js` runs one script.
   `--shots DIR` = screenshots of every page, desktop + phone, light + dark, guest + member: Read them.
5. Commit only your files as arkulinskis with the Co-Authored-By line; `git push origin master`.
   New tables/columns: tell the user to accept the **Schema Mismatch** alert ("The schema of the source code is correct").

## Architecture

```
anvil.yaml                 startup: module `startup`; db_schema; services; head_html (fonts, Prepsto, theme assets with ?v=)
client_code/
  startup.py               get_me, Privacy & Terms kit, router.start()
  router.py                PAGES (who may open each page), NAV (main menu), _form (page -> Form), go/href/replace
  state.py                 me(), call() (expected {"ok": False} -> toast + None), toast(), store, set_attr, dates
  auth.py                  sign in / up / reset / Continue with Google / sign out
  legal.py                 Privacy & Terms (installed from APP_MAKER/legal-kit; don't edit here)
  Layouts/Shell            header + account menu + footer + phone tab bar; slot "content"; refresh(page)
  Pages/                   Landing, Auth, Home (EXAMPLE), Profile, Admin (overview, feedback, users, demo data)
  Components/              custom components (Initials = the example); wrap any JS engine here
  Items/                   RepeatingPanel item templates: NavLink, ItemCard (EXAMPLE), FeedbackRow, UserRow
  Dialogs/                 dialog Forms for alert(): AddItem (EXAMPLE)
server_code/               common.py (C.*), Accounts, Admin, DemoData, Feedback, ExampleItems (EXAMPLE), SchemaCheck
theme/assets/              app.css (tokens + pages + the role layer), icons.css (generated), app-kit.js, theme.css
                           (loading spinner), icon.svg + PNGs (tools/make_icons.py)
tools/                     check.py, assets.py, build_icons.py, make_icons.py, ui_test.py + ui/, live/drive.mjs, testing/
```

## How things are done here

- **Page** = `client_code/Pages/X/` with `<anvil-form layout="Osinty.Layouts.Shell"><anvil-block slot="content">`
  and `class X(XTemplate)` taking `args=()` (the URL parts after `#x/`). Register it in router.py: `PAGES`, `_form`,
  and `NAV` if it belongs in the menu (max 4). Add its address to tools/ui/phone.js and its journey to flow.js.
- **The layout is reused between pages** (open_form keeps the Shell when the layout matches): anything in the Shell
  that depends on the user or the page goes in `Shell.refresh(page)`.
- **Navigation** = plain `<a href="#page">`; in code `router.go("page", arg)`; build links with `router.href`.
- **Static copy** = plain HTML in the template. **Text that changes** = a `Label` (role for the look).
- **Actions** = Anvil `Button` + `@handle("name", "click")`, roles `["btn", "btn-primary", "ic-plus"]`. Button roles
  are aliases of `.ui-btn` in app.css: `btn-primary`, `btn-ghost`, `btn-danger` + `btn-solid`, `btn-sm`, `btn-lg`,
  `btn-icon`, `btn-block`. Icons: role `ic-<name>` on Buttons/Links, `<i class="ic ic-<name>">` in HTML
  (names in app-kit.js `UI.ICONS`; add one there and run tools/build_icons.py).
- **Inputs** = TextBox / TextArea / DropDown / CheckBox (styled by app.css through `.ui input`, `.ui textarea`).
  Read `.text` / `.selected_value` / `.checked`; `pressed_enter` for Enter.
- **Plain HTML that changes** = `anvil:name="x"`, then `self.x.visible`, `self.x.classes["on"] = ...`,
  `self.x.style[...]`; attributes with `state.set_attr(self.x, "href", ...)`. Native clicks:
  `anvil:on-dom:click="self.x_click"` + `def x_click(self, event)`.
- **Lists** = `RepeatingPanel` + an `Items/` Form; never build repeated HTML strings. Bind fields in the item template
  (`bind:text="self.item['title']"`). Grid/flex CSS goes on the panel's items container: `.anvil-role-<role> > div`.
  Item -> page: `self.parent.raise_event("x-something", ...)` + `panel.add_event_handler("x-something", ...)`.
  Role `contents` lets a panel's items join the surrounding grid.
- **Dialogs** = a Form in `Dialogs/`, `alert(Form(...), buttons=[], role="app-dialog")`; it closes itself with
  `self.raise_event("x-close-alert", value=...)`. Yes/no: `confirm(text, title=..., buttons=[("Cancel", False), ("Delete", True)])`.
- **Toasts** = `state.toast(msg, "ok" | "error")` (Anvil Notification with roles).
- **Server calls** = `state.call("fn", ...)` for normal flows (expected `{"ok": False, "error"}` -> toast, returns None);
  a page that shows a friendly state instead (not found, private) calls `anvil.server.call` and checks `ok` itself.
  Server functions: `@anvil.server.callable(require_user=True)`, `C.require_user()` / `C.require_admin()`, ownership
  checks, return plain dicts (`C.ok(...)` / `C.fail("...")`), never other people's emails. Tables are `client: none`.
- **JavaScript** only for engines Python is too slow for (canvas, SVG drawing, WebGL, audio, maps, PDF): put it in
  `theme/assets/<name>.js`, load it in head_html (then `python tools/assets.py`), wrap it in one Python module
  (`from anvil.js import window`) and/or a `Components/` custom component. Little Hero Books is the worked example.

- **Accessibility (WCAG 2.2 AA, the legal bar; 2026-11-04)**: tools/ui/a11y.js runs axe-core on every page (light +
  dark, guest + member) and fails on serious problems; add new pages to its PUBLIC/MEMBER lists. The rules:
  - Text colours reach 4.5:1 on every surface: check new tokens (`--c-faint`, `--c-accent` used as text, status
    colours on their `-soft` fills). Text on good/bad/warn fills is `var(--c-on-status)` (white light, ink dark).
  - Every field has a name: wrap it in `<label class="ui-field"><span>Caption</span>...</label>`, or
    `state.set_control_attr(box, "aria-label", "...")` when the caption isn't a label (set it AFTER `.items` on a
    DropDown: Anvil rebuilds the select). Name/email/phone/password get `autocomplete` (set_control_attr).
  - The page's title Label is a heading: `state.heading(label, 1)` (one per page; Labels render as divs).
  - Toggle buttons say they're on: `.ui-seg` buttons get aria-pressed from the "on" class automatically (app-kit.js);
    elsewhere `state.set_control_attr(btn, "aria-pressed", ...)`. Never `role="tablist"` without real tabs.
  - Messages that appear are read out: roles msg-error/msg-note get role alert/status automatically; other changing
    Labels: `state.live(label)`. Hidden text just for screen readers: Label role `sr`.
  - When a click redraws a RepeatingPanel, keep the keyboard's place: give the item's button a `data-key` and call
    `state.refocus(panel, key)` after the event (PlanPlate's Items/Chip). Buttons have no `.focus()`: `state.focus(btn)`.
  - Images: content images get real alt text (photos: their caption); decorative ones `alt=""`; a Button icon image
    is set to alt="" automatically. Hidden anti-spam fields: `tabindex=-1`, `autocomplete=off`.

- **Design kit (2026-11-05)**: `APP_MAKER/design/README.md` is the bar for every visual change (craft floor, the
  "AI-made" tells, motion rules, worst-case data). app.css carries its CSS between `design-kit:start/end` (easing and
  duration tokens, browser surfaces, text wrapping, press feedback, gentle reduced motion): every transition uses
  `--ease-*` / `--dur-*`, no `ease-in`, no `transition: all`, no eyebrow labels, no gradient text. Checks:
  `python -I APP_MAKER/tools/design_check.py osinty` (source; check.py prints its summary) and tools/ui/design.js
  (rendered, desktop + phone, inside ui_test.py; add new pages to its PUBLIC/MEMBER). Deliberate exceptions:
  `design-ok: <rule>` comment on the line.

## Recipes

- **New table or column:** `db_schema` in anvil.yaml (same shape as the existing tables, `client: none`), then add it
  to server tests. Deploy, then the Schema Mismatch step. Personal data -> the legal kit (below).
- **New server function:** in a server module + tests in tools/testing/test_server.py (happy path, bad input,
  someone not allowed; public ones in `PUBLIC`).
- **Demo content:** DemoData.py (`is_demo=True`, `DEMO_TABLES`, children first).
- **Restyle:** tokens at the top of app.css (light and dark blocks), fonts in head_html, the spinner in theme.css
  (`python -I APP_MAKER/tools/loaders.py apply osinty <preset>`), `LEGAL_THEME` in startup.py.
- **Icon:** edit theme/assets/icon.svg, `python -I tools/make_icons.py`, then `python tools/assets.py`.

- **Guest training run (case #1):** `router.OPEN_ARGS` opens `#cases/c1` to anyone. CaseDesk guest mode keeps the
  run in `UI.store` key `os-trial` (JSON string) and calls the stateless `try_case/try_search/try_hint/try_answer`
  (Cases.py), which re-check the run (`clean_trial`) and send it back; pins stay client-side. `router.after_sign_in`
  calls `claim_trial` (XP once, answers re-checked). To open another case to guests, add it to OPEN_ARGS and make
  TRIAL_CASE a set.
- **Academy content (course expansion 2026-11-28):** modules 1-8 in `server_code/lessons_content.py`; their worked
  examples + 4th quiz question in `lessons_extra.py` (EXTRA, merged at import); modules 9-14 in `lessons_new.py`
  (NEW_MODULES, same shape plus `example` {title, steps, result}, `mistakes` [..], `sources` [[label, https url]]).
  The Lesson page shows the optional boxes only when present. New questions are written with the right option second;
  `lessons_content._spread` rotates their options by a crc32 of the question text so answers land in every position
  (stable, never random). Pass mark = two thirds rounded up (Academy._xp_for). test_server.py checks every lesson has a
  worked example and 4+ questions, and every tool id exists. Facts must be source-checked; date-sensitive rules
  (US beneficial ownership, UK ID verification, California DROP) are marked "as of November 2026": re-check them.
- **Case files #7-#8** live in `server_code/cases_more.py` (MORE_CASES, appended to cases_content.CASES). Append new
  cases there or in a new module; never renumber ids (runs and stats use them).
- **Client chair:** content in `server_code/chair_content.py` (append clients, never renumber ids: the daily deal and
  vote counts use them). `Chair.deal(day)` = seeded shuffle per 10-day cycle; day #1 = 2026-11-20 (UTC). Tables
  `chair_stats` / `chair_runs` are read with try/except, so the page works before the schema is accepted.
- **Kit check-up:** every tool in `os_data.TOOLS` has `checked` (YYYY-MM) and optional `status` + `note`. Re-check the
  list by hand every few months and bump `checked`; Admin -> Training -> Check tool links stores pings in app_settings
  `tool_check` (urllib in threads, 24 s deadline).

## Gotchas

- The local App Server (1.18) lags hosted Anvil: no `HtmlComponent.attrs` (use state.set_attr), `Notification(role=)`
  raises (state.toast falls back), notifications are `.anvil-alert[data-notify]`, components are wrapped in
  `<anvil-dropzone>` (app.css: `display: contents`). app.css styles both. Test on hosted Anvil too for big changes.
- Anvil's alert() without `large=True` is a 300 px modal: our role `app-dialog` widens it.
- Headless Chrome: Anvil's service worker breaks reused profiles (drive.mjs bypasses it); phone width needs device
  emulation (`MOBILE=390,844`), windows can't go below ~500 px.
- `require_secure_passwords` rejects leaked passwords: tests use random ones.
- Heredocs in the Bash tool mangle quotes: write files with the Write tool.
- A script's `el.focus()` doesn't always match `:focus-visible`, so tests check focus rings through the CSS rules,
  not computed styles. Never put `outline: none` on `input:focus` without `:not([type=checkbox]):not([type=radio])`.
- Never write Anvil's theme-colour token pattern (percent, `color:`, name, percent) in theme.css.

## Privacy & Terms (legal kit)

From `C:/Users/arkvi/Documents/CLAUDE/APP_MAKER/legal-kit`: change `apps/osinty.json`, then there
`python -I build.py osinty && python -I install.py osinty` (writes theme/assets/legal-kit.js,
client_code/legal.py, server_code/legal_server.py and the head_html tag), then `python tools/assets.py` and deploy.
Sign-up keeps the tick box (`legal.consent_field()` in Pages/Auth). Feedback = Prepsto only ("Submit feedback").
- Client and server modules share ONE Python package: a server module can't have the same name as a client
  package or module (server `Items.py` + client `Items/` = "Cannot resolve imported module"). The template's example
  server module is `ExampleItems.py` for that reason.
- **Safety line (2026-12-26):** invented people and places on `.example` only. Nothing may look up, track or profile a real person,
  and the field kit isn't extended towards that. `#protect` never explains how to find anybody. No public gallery of instructors' cases.
- **Case ids:** `c*` cabinet, `b*` thinking traps, `s26xx` season (server hides them until their month), `f*` French, `x*` an
  instructor's own, `<case>@<TASK>` class work. `Cases.resolve()` decides who may open what. Answers stay on the server.
- **Season stock ends March 2027:** add to `cases_season.py` (with `month` and `solution`) or change the text on `#cases` and the landing.
- **Evidence board:** state from `client_code/evidence.py`, drawn by `theme/assets/os-nd.js` through `Components/BoardStage`; the same facts
  must stand in words beside it. New CSS classes start with `osn-`.

## Recorded lessons
`#audio` (Pages/Audio) and the bar on lesson pages (Components/RecordingBar) play the course read aloud, from the private Cloudflare bucket `yourupskill-voice`.
The paywall (server_code/Recordings.py) is ALWAYS up, also before a Stripe key exists: only the free sample plays without a purchase. App Secret `voice_key`.
Shared files: edit them in APP_MAKER/new-dawn/kit/voice and run `voice_rollout.py apply`, not here. `recordings_data.py` is generated. After changing course text: course-voice/run.py, media/voice/voice_r2.py upload, `voice_rollout.py data`.
Test: `python tools/testing/test_recordings.py`.

## First principles
`#principles` (Pages/Principles) and the strip on lesson pages (Components/PrincipleStrip): the few principles of this field, the rule sold in place of each, a sorting drill, and which principle every lesson trains.
Texts: APP_MAKER/principles/content/osinty.json, never `content_principles.py` (generated). Shared files: APP_MAKER/principles/kit. Every text there is also recorded, so after a change follow the steps at the top of APP_MAKER/principles/rollout.py.
A new lesson needs a line under `pages`. Test: `python tools/testing/test_principles.py`.
