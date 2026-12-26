import json

from anvil import *
import anvil.js
import anvil.server
from anvil.js import window

from ._anvil_designer import CaseDeskTemplate
from ... import evidence, french, os_kit, router, state

TRIAL_KEY = "os-trial"  # a guest's training run, in this browser (router.after_sign_in banks it)
GUEST_CASES = ("c1", "f1")  # open without an account (server: Cases.TRIAL_CASES)


def trial_get():
    try:
        t = json.loads(state.store_get(TRIAL_KEY, "") or "{}")
        return t if isinstance(t, dict) else {}
    except Exception:
        return {}


def trial_for(case_id):
    """The guest's run, if it is a run of this case (runs from before the French pack have no name: they are c1)."""
    t = trial_get()
    return t if (t.get("case") or "c1") == case_id else {}


def trial_set(t):
    state.store_set(TRIAL_KEY, json.dumps(t) if t else "")


class CaseDesk(CaseDeskTemplate):
    """#cases/<caseId>: the case desk. Briefing + exhibits, the terminal (search the case's fictional sources), results
    you can pin, the notebook, the questions, the law and ethics decisions, your evidence board (3D) with the weighing of
    each document, and the report. Clicking an exhibit or `code` in a document copies it into the search box (the pivot).
    Server: Cases.py (get_case, case_search, case_gate, case_pin, case_board, case_report, case_theory, case_hint,
    case_answer, case_reset). Items reach the page through item["host"].
    A case id can be a class task ("c3@CODE"): same desk, with the instructor's note. Cases with lang "fr" get French
    wording (french.py and data-fr in the template).

    Guest mode (signed out, GUEST_CASES only): the training run. The run lives in this browser (TRIAL_KEY) and goes to
    the stateless try_* functions, which check it again and send it back; pins, weights and the report stay in the
    browser. "Join the Bureau" remembers the case, and router.after_sign_in banks the run (claim_trial)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.case_id = args[0] if args else ""
        self.results: list = []
        self.new_ids: list = []
        self.log_html = ""
        self.focus_card = None
        self.lang = "en"
        self.guest = not state.me() and self.case_id in GUEST_CASES
        self.trial: dict = trial_for(self.case_id) if self.guest else {}
        self.guest_bar.visible = self.guest
        self.sure_box.items = [("%d%%" % x, x) for x in (50, 60, 70, 80, 90, 100)]
        self.sure_box.selected_value = 70
        for k, v in (("aria-label", "Search query"), ("autocomplete", "off"), ("spellcheck", "false"), ("maxlength", "120")):
            state.set_control_attr(self.query_box, k, v)
        d = anvil.server.call("try_case", self.trial, self.case_id) if self.guest else anvil.server.call("get_case", self.case_id)
        ok = bool(d and d.get("ok"))
        self.missing.visible = not ok
        self.desk.visible = ok
        if ok:
            self.info, self.sources, self.st = d["case"], d["sources"], d["state"]
            self.lang = self.info["lang"]
            self.src = self.info["sources"][0]
            self._keep_trial(d)
            router.set_title(self.info["title"])
            if self.lang == "fr":
                self._in_french()
            self._draw_all()

    def t(self, text):
        return french.tr(self.lang, text)

    def _in_french(self):
        french.apply(self)
        state.set_attr(self.desk, "lang", "fr")
        self.run_button.text, self.reset_button.text = self.t("Run"), self.t("Restart")
        self.debrief_button.text, self.join_button.text = self.t("Read the debrief"), self.t("Join the Bureau")
        state.set_control_attr(self.query_box, "aria-label", "Recherche")

    # ------------------------------------------------------------------ guest helpers
    def _keep_trial(self, reply):
        """Guests: keep the run the server checked and sent back."""
        if self.guest and reply and reply.get("trial") is not None:
            self.trial = reply["trial"]
            trial_set(self.trial)

    def _call(self, member_fn, guest_fn, *args):
        """state.call for members, the try_* twin (+ the run) for guests."""
        if self.guest:
            r = state.call(guest_fn, *(args + (self.trial, self.info["id"])))
            self._keep_trial(r)
            return r
        return state.call(member_fn, self.info["id"], *args)

    @handle("join_button", "click")
    def join_button_click(self, **event_args):
        router.remember_after(router.href("cases", self.case_id))
        router.go("auth", "signup")

    # ------------------------------------------------------------------ drawing
    def _draw_all(self):
        i, n, fr = self.info, self.dom_nodes, self.lang == "fr"
        n["title"].textContent = i["title"]
        n["file"].textContent = ("Dossier %s · Opération %s · %s" if fr else "File #%s · Operation %s · %s") % (i["num"], i["codename"], i["level"])
        n["client"].textContent = ("Client : " if fr else "Client: ") + (i["client"] or "")
        n["brief"].innerHTML = os_kit.paras(i["brief"])
        self.exhibits_panel.items = [{"label": e[0], "value": e[1], "host": self} for e in i["exhibits"]]
        self._draw_notice()
        self._draw_sources()
        self._draw_score()
        self._draw_questions()
        self._draw_results()
        self._draw_notes()
        self._draw_gates()
        self._draw_theory()
        self._draw_board()
        self._draw_report()
        self._log(self.log_html or self.t("Ready. Pick a source, type a query, press Run."))

    def _draw_notice(self):
        """Class work says so, with the instructor's note; a season case says when its solution comes out."""
        i, st, n = self.info, self.st, self.dom_nodes
        task, text = i.get("task"), ""
        if task:
            text = "Class work for %s. Your instructor sees what you do on this page: searches, decisions, evidence, answers and report." % task["class"]
            if task["due"]:
                text += " Due %s." % os_kit.long_date(task["due"])
            if task["note"]:
                text += " \"%s\"" % task["note"]
        elif i["kind"] == "own":
            text = "You wrote this case. This is how your students will meet it; your own run earns no XP."
        elif i["kind"] == "season":
            text = ("The month is over: the way through is at the bottom, and playing is practice without XP." if st.get("solution")
                    else "Case of the month. You'll hear at once if your answers are right; the way through comes out on %s, for everybody." % os_kit.long_date(st["solution_from"]))
        elif i["trap"] and st["status"] in ("new", "open"):
            text = "This case is built around a thinking trap. Write down your first idea before you search, and see what happens to it."
        self.notice.visible = bool(text)
        n["notice_text"].textContent = text
        self.report_case_button.visible = bool(task and task["own"])
        sol = st.get("solution")
        self.solution_part.visible = bool(sol)
        n["solution"].innerHTML = os_kit.paras(sol or [])

    @handle("report_case_button", "click")
    def report_case_button_click(self, **event_args):
        from ...Dialogs.ReportCase import ReportCase
        r = alert(ReportCase(), buttons=[], role="app-dialog", dismissible=True)
        if r and state.call("report_case", self.info["id"], r["reason"], r["details"]):
            state.toast("Thank you. An admin will read the case.", "ok")

    # ------------------------------------------------------------------ law and ethics decisions
    def _draw_gates(self):
        gates = self.st["gates"]
        self.gates_part.visible = bool(gates)
        self.gates_panel.items = [dict(g, label=self.source_label(g["src"]) if g["src"] else "", lang=self.lang, host=self) for g in gates]

    def open_gate(self, gid):
        """Show a decision. True when the way is open afterwards."""
        from ...Dialogs.Gate import Gate
        gate = next(g for g in self.st["gates"] if g["id"] == gid)
        alert(Gate(gate=gate, lang=self.lang, decide=lambda oid: self._decide(gid, oid)), buttons=[], role="app-dialog", large=True, dismissible=True)
        return next(g for g in self.st["gates"] if g["id"] == gid)["done"]

    def _decide(self, gid, oid):
        r = self._call("case_gate", "try_gate", gid, oid)
        if not r:
            return None
        self.st = r["state"]
        self._draw_gates()
        self._draw_score()
        self._draw_board()
        self._draw_report()
        return next(g for g in self.st["gates"] if g["id"] == gid)

    # ------------------------------------------------------------------ bias traps: first idea, then conclusion
    def _draw_theory(self):
        th, n = self.st.get("theory"), self.dom_nodes
        self.theory_part.visible = bool(th)
        if not th:
            return
        solved = bool(th.get("right"))
        ready = bool(th.get("first")) and all(q.get("answer") for q in self.st["questions"]) and not th.get("final")
        names = {o["id"]: o["text"] for o in th["options"]}
        n["theory_ask"].textContent = th["ask"]
        if solved:
            n["theory_head"].textContent = "The trap in this case: " + th["name"]
        elif ready:
            n["theory_head"].textContent = "Your conclusion"
        else:
            n["theory_head"].textContent = "Your first idea" if not th.get("first") else "Your first idea is on file"
        n["theory_note"].textContent = ("Be honest: what do you believe right now, after the briefing? Nobody marks this." if not th.get("first")
                                        else "\"%s\". Now try to prove yourself wrong: which document would clear it?" % names[th["first"]] if not (ready or solved)
                                        else "You've read the evidence. What do you say now, and how sure are you?" if ready else "")
        self.sure_part.visible = ready
        self.theory_choice.visible = not th.get("first") or ready
        self.theory_box.items = [(o["text"], o["id"]) for o in th["options"]]
        if ready:
            self.theory_box.selected_value = th["first"]
        self.theory_button.text = "File my conclusion" if ready else "Write it down"
        self.trap_result.visible = solved
        if solved:
            hit, first_hit = th["final"] == th["right"], th["first"] == th["right"]
            n["trap_verdict"].textContent = ("You concluded: \"%s\", %d%% sure. " % (names[th["final"]], th["sure"])) + (
                "Right." if hit else "The evidence says: \"%s\". %s" % (names[th["right"]], th.get("result") or ""))
            n["trap_first"].textContent = ("Your first idea was already right, so ask yourself if you would have checked it as hard." if first_hit else
                                           "Your first idea was \"%s\", and you changed your mind when the evidence did. That's the skill." % names[th["first"]] if hit else
                                           "Your first idea was \"%s\"." % names[th["first"]])
            n["trap_why"].textContent = "Why it was tempting: " + th["tempting"]
            found = [d["title"] for d in self.st["found"] if d["id"] in th["breaker"]]
            n["trap_break"].textContent = "What breaks it: " + ("; ".join(found) + "." if found else "a document you haven't opened. Look in the registers and the archive.")
            self.trap_lesson.visible = bool(th.get("lesson"))
            if th.get("lesson"):
                state.set_attr(self.trap_lesson, "href", router.href("academy", th["lesson"]))

    @handle("theory_button", "click")
    def theory_button_click(self, **event_args):
        stage = "final" if self.st["theory"].get("first") else "first"
        if not self.theory_box.selected_value:
            return
        r = state.call("case_theory", self.info["id"], stage, self.theory_box.selected_value, int(self.sure_box.selected_value or 70))
        if not r:
            return
        self.st = r["state"]
        self._draw_theory()
        self._draw_board()
        if stage == "final":
            self._draw_score()
            self._draw_questions()
            self._draw_notice()
            os_kit.celebrate(r)
            anvil.js.get_dom_node(self.theory_part).scrollIntoView({"behavior": "smooth", "block": "start"})
        else:
            state.toast("On file. Now search.", "ok")

    # ------------------------------------------------------------------ the evidence board
    def _claims(self):
        out = []
        for q in self.st["questions"]:
            out.append({"id": q["id"], "text": q["answer"] if q.get("answer") else q["text"]})
        th = self.st.get("theory")
        if th and th.get("first"):
            out.append({"id": "trap", "text": next(o["text"] for o in th["options"] if o["id"] == (th.get("final") or th["first"]))})
        return out

    def _board_docs(self):
        links = self.st["board"]["links"]
        return [d for d in self.st["found"] if d.get("pinned") or links.get(d["id"])]

    def _board_state(self):
        b = self.st["board"]
        return evidence.board_state(self._board_docs(), self._claims(), b["grades"], b["links"], self.st["tainted"], self.st["pivots"],
                                    {k: v["label"] for k, v in self.sources.items()}, self.lang, self.focus_card)

    def _draw_board(self, rows=True):
        docs, b = self._board_docs(), self.st["board"]
        self.board_empty.visible = not docs
        self.board_part.visible = bool(docs)
        if not docs:
            return
        shown = self._board_state()
        self.stage.draw(shown, self._board_pick)
        self.claims_panel.items = [dict(c, lang=self.lang) for c in shown["claims"]]
        if rows:
            qs = [{"id": c["id"], "n": i + 1, "text": c["text"]} for i, c in enumerate(self._claims())]
            self.weigh_panel.items = [{"doc": d, "grade": b["grades"].get(d["id"], ""), "links": b["links"].get(d["id"]) or [], "questions": qs,
                                       "off": d["id"] in self.st["tainted"], "label": self.source_label(d["src"]), "lang": self.lang, "host": self} for d in docs]

    def _board_pick(self, kind, key):
        self.focus_card = key if kind == "card" and self.focus_card != key else None
        self._draw_board(rows=False)

    def weigh(self, doc_id, grade):
        self.st["board"]["grades"][doc_id] = grade
        self._board_changed()

    def tie(self, doc_id, qid, flag):
        links = self.st["board"]["links"]
        links[doc_id] = [q for q in (links.get(doc_id) or []) if q != qid] + ([qid] if flag else [])
        self._board_changed()

    def _board_changed(self):
        self._draw_board(rows=False)
        if self.guest:
            self.trial["board"] = self.st["board"]
            trial_set(self.trial)
        else:
            state.call_quiet("case_board", self.info["id"], self.st["board"])

    # ------------------------------------------------------------------ the report
    def _draw_report(self):
        b, off = self.st["board"], self.st["tainted"]
        self.report_part.visible = bool(self.st["found"])
        docs = sorted(self.st["found"], key=lambda d: 0 if d.get("pinned") else 1)
        self.writer.set(self.st["report"], [{"id": d["id"], "label": d["title"], "src": d["src"], "grade": b["grades"].get(d["id"], ""), "url": d.get("url") or "",
                                             "off": d["id"] in off} for d in docs], self._save_report, self.info["title"], self.lang)

    def _save_report(self, data):
        if self.guest:
            self.trial["report"] = self.st["report"] = data
            trial_set(self.trial)
            return data
        r = state.call("case_report", self.info["id"], data)
        if r:
            self.st["report"] = r["report"]
        return r and r["report"]

    def report_toggle(self, event):
        """Opening the report: its source list follows what was found and graded meanwhile."""
        if event.target.open and not self.writer._dirty:
            self._draw_report()

    def _draw_sources(self):
        self.sources_panel.items = [{"id": s, "label": self.sources[s]["label"], "on": s == self.src, "host": self}
                                    for s in self.info["sources"]]
        self.query_box.placeholder = self.sources[self.src]["hint"]

    def _draw_score(self):
        st, n = self.st, self.dom_nodes
        solved = st["status"] == "solved"
        self.closed_stamp.visible = solved
        n["score_label"].textContent = self.t("Best score" if solved else "Score if you crack it now")
        n["score"].textContent = str(st["best"] if solved else st["score"])
        self.reset_button.visible = st["status"] != "new"
        if self.guest:
            n["score_label"].textContent = self.t("Training score" if solved else "Score if you crack it now")

    def _draw_questions(self):
        qs = self.st["questions"]
        done = len([q for q in qs if q.get("answer")])
        self.dom_nodes["q_count"].textContent = "%d/%d" % (done, len(qs))
        self.dom_nodes["q_count"].className = "ui-badge" + (" good" if done == len(qs) else "")
        self.questions_panel.items = [dict(q, n=k + 1, host=self) for k, q in enumerate(qs)]
        self.debrief_button.visible = bool(self.st.get("debrief"))

    def _draw_results(self):
        self.results_panel.items = [{"doc": d, "new": d["id"] in self.new_ids, "host": self} for d in self.results]

    def _draw_notes(self):
        found = self.st["found"]
        pinned = [d for d in found if d.get("pinned")]
        self.dom_nodes["notes_count"].textContent = ("%d trouvés · %d épinglés" % (len(found), len(pinned)) if self.lang == "fr"
                                                     else "%s · %d pinned" % (state.plural(len(found), "document"), len(pinned)))
        ordered = sorted(found, key=lambda d: 0 if d.get("pinned") else 1)
        self.notes_panel.items = [{"doc": d, "host": self} for d in ordered]
        self.notes_empty.visible = not found

    def _log(self, html):
        self.log_html = html
        self.dom_nodes["log"].innerHTML = html

    def source_label(self, src):
        return self.sources.get(src, {}).get("label", src)

    # ------------------------------------------------------------------ the terminal
    def pick_source(self, src):
        self.src = src
        self._draw_sources()
        self.query_box.focus()

    def use_query(self, text):
        """The pivot: an exhibit or a `code` value goes into the search box."""
        self.query_box.text = text
        self.query_box.focus()
        anvil.js.get_dom_node(self.term).scrollIntoView({"behavior": "smooth", "block": "center"})
        state.toast(self.t("Copied into the search box. Pick a source and Run."))

    @handle("query_box", "pressed_enter")
    def query_box_pressed_enter(self, **event_args):
        self.run_button_click()

    @handle("run_button", "click")
    def run_button_click(self, **event_args):
        q = (self.query_box.text or "").strip()
        if not q:
            return
        self.run_button.enabled = False
        try:
            if self.guest:
                r = anvil.server.call("try_search", self.src, q, self.trial, self.info["id"])
                self._keep_trial(r)
            else:
                r = anvil.server.call("case_search", self.info["id"], self.src, q)
        finally:
            self.run_button.enabled = True
        if r.get("gate"):  # the law and ethics decision comes first, then the search goes on by itself
            self._log("&gt; " + os_kit.esc(r["error"]))
            if self.open_gate(r["gate"]):
                self.run_button_click()
            return
        if not r.get("ok"):
            self._log("&gt; <b>error</b>: " + os_kit.esc(r.get("error")))
            return
        self.results, self.new_ids = r["results"], r["new"]
        known = [d["id"] for d in self.st["found"]]
        self.st["found"] = self.st["found"] + [d for d in r["results"] if d["id"] not in known]
        if self.st["status"] == "new":
            self.st["status"] = "open"
            self._draw_score()
        self.st["pivots"] = r["pivots"] if "pivots" in r else r["state"]["pivots"]
        label = os_kit.esc(self.source_label(self.src))
        if r["results"]:
            what = (("%d résultat%s, %d nouveau%s" % (len(r["results"]), "s" if len(r["results"]) > 1 else "", len(r["new"]), "x" if len(r["new"]) > 1 else "")) if self.lang == "fr"
                    else state.plural(len(r["results"]), "result") + ((", %d new" % len(r["new"])) if r["new"] else ""))
        else:
            what = self.t("no results. Try other keywords, a different source, or something you found earlier.")
        self._log('&gt; <b>%s</b>: "%s": %s' % (label, os_kit.esc(r["query"]), what))
        self._draw_results()
        self._draw_notes()
        self._draw_board()
        if not self.writer._dirty:
            self._draw_report()
        if r["results"] and window.innerWidth < 900:
            anvil.js.get_dom_node(self.results_panel).scrollIntoView({"behavior": "smooth", "block": "start"})

    def toggle_pin(self, doc_id):
        doc = ([d for d in self.st["found"] if d["id"] == doc_id] or [None])[0]
        flag = not (doc and doc.get("pinned"))
        if self.guest:  # a guest's pins stay in this browser
            pins = [p for p in self.trial.get("pinned", []) if p != doc_id] + ([doc_id] if flag else [])
            self.trial["pinned"] = pins
            trial_set(self.trial)
            r = {"pinned": pins}
        else:
            r = state.call("case_pin", self.info["id"], doc_id, flag)
        if not r:
            return
        for d in self.st["found"] + self.results:
            d["pinned"] = d["id"] in r["pinned"]
        self._draw_results()
        self._draw_notes()
        self._draw_board()
        state.toast(self.t("Pinned to your board." if flag else "Unpinned."))

    # ------------------------------------------------------------------ questions
    def take_hint(self, qid):
        if not confirm(self.t("It costs 8 points off this case's score."), title=self.t("Take a hint?"),
                       buttons=[(self.t("Cancel"), False), (self.t("Show the hint"), True)], role="app-dialog"):
            return
        r = self._call("case_hint", "try_hint", qid)
        if not r:
            return
        for q in self.st["questions"]:
            if q["id"] == qid:
                q["hints"], q["hints_left"] = r["hints"], r["hints_left"]
        self.st["score"] = r["score"]
        if self.st["status"] == "new":
            self.st["status"] = "open"
        self._draw_questions()
        self._draw_score()

    def answer(self, qid, value, row):
        r = self._call("case_answer", "try_answer", qid, value)
        if not r:
            return
        keep = self.st["found"]
        self.st = r["state"]
        if len(keep) >= len(r["state"]["found"]):
            self.st["found"] = keep
        if not r["correct"]:
            row.shake()
            state.toast(self.t("That doesn't match the evidence. -4 points."), "error")
            self.st["score"] = r["score"]
            self._draw_score()
            return
        self._draw_questions()
        self._draw_score()
        self._draw_theory()
        self._draw_board()
        if r.get("solved") and not self.st.get("debrief"):  # a season case: right, and the way through stays closed
            os_kit.celebrate(r)
            state.toast("Closed. The way through comes out on %s." % os_kit.long_date(self.st["solution_from"]), "ok")
        elif r.get("solved") and self.guest:
            window.setTimeout(anvil.js.report_exceptions(lambda: self._debrief(r)), 500)
        elif r.get("solved"):
            os_kit.celebrate(r)
            window.setTimeout(anvil.js.report_exceptions(lambda: self._debrief(r)), 2600 if r.get("rank_up") else 700)
        else:
            state.toast(self.t("Correct. Keep digging."), "ok")

    def _debrief(self, res=None):
        from ...Dialogs.Debrief import Debrief
        waiting = (res or {}).get("xp_waiting") or int(round(self.info["xp"] * (self.st.get("best") or 100) / 100.0))
        choice = alert(Debrief(title=self.info["title"], debrief=self.st.get("debrief") or [], result=res,
                               guest_xp=waiting if self.guest else None, lang=self.lang, no_xp=not self.info["xp"]),
                       buttons=[], role="app-dialog", large=True, dismissible=True)
        if choice == "join":
            self.join_button_click()
        elif choice == "next":
            router.go(*(("class",) if self.info.get("task") else ("fr",) if self.lang == "fr" else ("cases",)))

    @handle("debrief_button", "click")
    def debrief_button_click(self, **event_args):
        self._debrief(None)

    @handle("reset_button", "click")
    def reset_button_click(self, **event_args):
        text = self.t("Your notebook, board, answers and decisions are cleared.")
        if self.st.get("solved_once") and not self.guest:
            text += self.t(" Your XP and best score stay.")
        if not confirm(text, title=self.t("Restart this case?"), buttons=[(self.t("Cancel"), False), (self.t("Restart"), True)], role="app-dialog"):
            return
        if self.guest:
            trial_set({})
            self.trial = {}
            r = state.call("try_case", {}, self.info["id"])
            self._keep_trial(r)
        else:
            r = state.call("case_reset", self.info["id"])
        if r:
            self.st, self.results, self.new_ids, self.log_html = r["state"], [], [], ""
            self._draw_all()
