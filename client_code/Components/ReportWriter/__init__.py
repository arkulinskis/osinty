from anvil import *
from anvil.js import window

from ._anvil_designer import ReportWriterTemplate
from ... import french, os_kit, state

CONF = {"low": "low confidence", "moderate": "moderate confidence", "high": "high confidence"}
CONF_FR = {"low": "certitude faible", "moderate": "certitude moyenne", "high": "certitude élevée"}


class ReportWriter(ReportWriterTemplate):
    """Turns what you found into a short report with numbered sources: the answer first, facts apart from assessments, what
    isn't known, the other explanation. set(report, sources, save, title, lang) fills it; save(data) is the page's server
    call and returns the cleaned report (or None). sources = [{id, label, src, grade, url, off}] in reading order."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self._save = None
        self._dirty = False

    def set(self, report, sources, save, title, lang="en"):
        self._save, self._title, self._lang = save, title, lang
        self._sources = [dict(s, n=i + 1) for i, s in enumerate([s for s in sources if not s.get("off")])]
        r = report or {}
        self.answer_box.text, self.unknown_box.text, self.other_box.text = r.get("answer", ""), r.get("unknown", ""), r.get("other", "")
        for b, n in ((self.answer_box, 500), (self.unknown_box, 800), (self.other_box, 800)):
            state.set_control_attr(b, "maxlength", n)
        if lang == "fr":
            french.apply(self)
        for b, t in ((self.add_button, "Add a line"), (self.save_button, "Save the report"), (self.copy_button, "Copy as text"), (self.print_button, "Print or save as PDF")):
            b.text = french.tr(lang, t)
        self._lines(r.get("statements") or [])
        self.dom_nodes["sources"].innerHTML = "".join("<li>%s <span class=\"muted\">%s</span></li>" % (os_kit.esc(s["label"]), os_kit.esc(s["grade"] or french.tr(lang, "not graded"))) for s in self._sources)
        self.no_sources.visible = not self._sources
        self._dirty = False

    def _lines(self, lines):
        self.lines_panel.items = [{"line": dict({"text": "", "kind": "fact", "docs": [], "conf": ""}, **x), "sources": self._sources, "lang": self._lang, "host": self} for x in lines]

    def _rows(self):
        return [getattr(c, "data")() for c in self.lines_panel.get_components()]

    def data(self):
        return {"answer": self.answer_box.text or "", "statements": self._rows(), "unknown": self.unknown_box.text or "", "other": self.other_box.text or ""}

    def changed(self):
        self._dirty = True

    def drop(self, row):
        comps = self.lines_panel.get_components()
        rows = self._rows()
        self._lines([r for c, r in zip(comps, rows) if c is not row])
        self._dirty = True

    @handle("add_button", "click")
    def add_button_click(self, **event_args):
        self._lines(self._rows() + [{}])
        rows = self.lines_panel.get_components()
        state.focus(getattr(rows[-1], "text_box"))

    @handle("save_button", "click")
    def save_button_click(self, **event_args):
        self.save_button.enabled = False
        try:
            r = self._save(self.data()) if self._save else None
        finally:
            self.save_button.enabled = True
        if r:
            self._dirty = False
            state.toast(french.tr(self._lang, "Report saved."), "ok")

    def text(self):
        """The report as plain text (Markdown), numbered sources at the end."""
        d, fr = self.data(), self._lang == "fr"
        H = ("En bref", "Faits", "Appréciations", "Ce qu'on ne sait pas", "Autre explication", "Sources") if fr else ("Bottom line", "Facts", "Assessments", "What isn't known", "Another explanation", "Sources")
        num = {s["id"]: s["n"] for s in self._sources}
        words = CONF_FR if fr else CONF

        def lines(kind):
            return ["- %s%s%s" % (s["text"], "".join(" [%d]" % num[x] for x in s["docs"] if x in num), (" (%s)" % words[s["conf"]]) if s["conf"] else "")
                    for s in d["statements"] if s["kind"] == kind and s["text"]]
        out = ["# " + self._title, "", "## " + H[0], d["answer"] or "..."]
        for head, body in ((H[1], lines("fact")), (H[2], lines("assessment")), (H[3], [d["unknown"]] if d["unknown"] else []), (H[4], [d["other"]] if d["other"] else [])):
            if body:
                out += ["", "## " + head] + body
        used = {x for s in d["statements"] for x in s["docs"]}
        cited = [s for s in self._sources if s["id"] in used]
        if cited:
            out += ["", "## " + H[5]] + ["[%d] %s%s%s" % (s["n"], s["label"], (", " + s["url"]) if s.get("url") else "", (" (%s)" % s["grade"]) if s["grade"] else "") for s in cited]
        return "\n".join(out) + "\n"

    @handle("copy_button", "click")
    def copy_button_click(self, **event_args):
        os_kit.copy(self.text(), french.tr(self._lang, "Copied."))

    @handle("print_button", "click")
    def print_button_click(self, **event_args):
        """Print only this report: the sheet is built from the text and shown to the printer alone."""
        sheet = window.document.getElementById("osn-print") or window.document.createElement("article")
        sheet.id = "osn-print"
        parts = []
        for line in self.text().split("\n"):
            t = os_kit.esc(line.lstrip("#- ").strip())
            if line.startswith("## "):
                parts.append("<h2>%s</h2>" % t)
            elif line.startswith("# "):
                parts.append("<h1>%s</h1>" % t)
            elif line.startswith("- "):
                parts.append("<p class='li'>%s</p>" % t)
            elif t:
                parts.append("<p>%s</p>" % t)
        sheet.innerHTML = "".join(parts) + "<p class='foot'>%s</p>" % os_kit.today_long()
        window.document.body.appendChild(sheet)
        window.document.body.classList.add("osn-printing")
        window.print()
        window.setTimeout(lambda: window.document.body.classList.remove("osn-printing"), 400)
