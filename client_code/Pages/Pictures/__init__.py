import math

from anvil import *
import anvil.js
import anvil.server

from ._anvil_designer import PicturesTemplate
from ... import os_kit, state

KINDS = {"shadow": "Shadow", "signs": "Signs", "weather": "Weather"}


class Pictures(PicturesTemplate):
    """#pictures: three drawn pictures a day with a false caption: when, where, which day? Then practice without end.
    The server draws the picture and knows the answer (Pictures.py: pictures_today, pictures_more, pictures_answer).
    The shadow drill has a tool: pick an hour and see the shadow of a two-metre post from above."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        d = anvil.server.call("pictures_today")
        self.daily, self.picks, self.pic, self.practice = d["pictures"], d["done"], {}, False
        self.dom_nodes["tabs"].onclick = anvil.js.report_exceptions(self._tab_click)
        self.dom_nodes["options"].onclick = anvil.js.report_exceptions(self._option_click)
        self.dom_nodes["hour"].oninput = anvil.js.report_exceptions(self._hour)
        self.guest_note.visible = not state.me()
        self.member_note.visible = bool(state.me())
        self._show(next((p for p in self.daily if p["seed"] not in self.picks), self.daily[0]), False)

    def _tabs(self):
        out = []
        for i, p in enumerate(self.daily):
            got = self.picks.get(p["seed"])
            mark = "" if not got else ("<i class='ic ic-check' aria-label='right'></i>" if got["correct"] else "<i class='ic ic-x' aria-label='wrong'></i>")
            on = not self.practice and self.pic["seed"] == p["seed"]
            out.append("<button type='button' class='osn-chip%s' aria-pressed='%s' data-i='%d'>%d. %s %s</button>" % (" on" if on else "", "true" if on else "false", i, i + 1, KINDS[p["kind"]], mark))
        self.dom_nodes["tabs"].innerHTML = "".join(out)

    def _show(self, p, practice):
        self.pic, self.practice, n, esc = p, practice, self.dom_nodes, os_kit.esc
        self._tabs()
        n["title"].textContent, n["claim"].textContent, n["ask"].textContent, n["clue"].textContent = p["title"], p["claim"], p["ask"], p["clue"]
        n["picture"].innerHTML = p["svg"]
        t = p["table"]
        n["table"].innerHTML = "<table class='osn-table'><thead><tr>%s</tr></thead><tbody>%s</tbody></table>" % (
            "".join("<th scope='col'>%s</th>" % esc(h) for h in t["head"]),
            "".join("<tr><th scope='row'>%s</th>%s</tr>" % (esc(r[0]), "".join("<td>%s</td>" % esc(c) for c in r[1:])) for r in t["rows"]))
        n["options"].innerHTML = "".join("<button type='button' class='osn-option' data-i='%d'>%s</button>" % (i, esc(o)) for i, o in enumerate(p["options"]))
        self.verdict.visible = False
        self.sun_part.visible = bool(p.get("sun"))
        if p.get("sun"):
            n["hour"].min, n["hour"].max, n["hour"].value = "0", str(len(p["sun"]) - 1), str(len(p["sun"]) // 2)
            self._hour(None)

    def _hour(self, event):
        """The shadow of a two-metre post at one hour, from above, on one-metre tiles."""
        h, length, deg = self.pic["sun"][int(self.dom_nodes["hour"].value)]
        a = math.radians(deg)
        x, y = 110 + 15 * length * math.sin(a), 110 - 15 * length * math.cos(a)
        grid = "".join("<path d='M%d 5V215M5 %dH215' stroke='currentColor' stroke-opacity='.16'/>" % (k, k) for k in range(5, 216, 15))
        self.dom_nodes["dial"].innerHTML = ("<svg viewBox='0 0 220 220' role='img' aria-label='At %02d:00 the shadow is %.1f metres long'>%s<text x='110' y='17' text-anchor='middle' font-size='13' fill='currentColor'>N</text>"
                                            "<path d='M110 110L%.1f %.1f' stroke='currentColor' stroke-width='5' stroke-linecap='round'/><circle cx='110' cy='110' r='6' fill='var(--c-brand)'/></svg>") % (h, length, grid, x, y)
        self.dom_nodes["hour_text"].textContent = "%02d:00: %.1f metres, towards %d°" % (h, length, deg)
        self.dom_nodes["hour"].setAttribute("aria-valuetext", str(self.dom_nodes["hour_text"].textContent))

    def _tab_click(self, event):
        b = event.target.closest("[data-i]")
        if b:
            self._show(self.daily[int(b.getAttribute("data-i"))], False)

    def _option_click(self, event):
        b = event.target.closest("[data-i]")
        if not b:
            return
        r = state.call("pictures_answer", self.pic["seed"], int(b.getAttribute("data-i")))
        if not r:
            return
        n, chosen = self.dom_nodes, int(b.getAttribute("data-i"))
        for el in os_kit.nodes(n["options"], "button"):
            i = int(el.getAttribute("data-i"))
            el.disabled = True
            el.className = "osn-option" + (" right" if i == r["right"] else " wrong" if i == chosen else "")
        n["picture"].innerHTML = r["svg"]
        n["head"].textContent = "Right." if r["correct"] else "You trusted the caption." if r["trusted"] else "Not quite."
        n["why"].textContent = r["why"]
        self.verdict.visible = True
        self.verdict.classes["bad"] = not r["correct"]
        if not self.practice and self.pic["seed"] not in self.picks:
            self.picks = dict(self.picks)
            self.picks[self.pic["seed"]] = {"choice": chosen, "correct": r["correct"]}
        self._tabs()
        left = [p for p in self.daily if p["seed"] not in self.picks]
        self.next_button.text = "Next picture" if left else "Another one to practise"
        os_kit.celebrate(r)

    @handle("next_button", "click")
    def next_button_click(self, **event_args):
        left = [p for p in self.daily if p["seed"] not in self.picks]
        if left:
            self._show(left[0], False)
        else:
            r = state.call("pictures_more", self.pic["kind"] if self.practice else None)
            if r:
                self._show(r["picture"], True)
        anvil.js.get_dom_node(self.sheet).scrollIntoView({"behavior": "smooth", "block": "start"})

    def _practise(self, kind):
        r = state.call("pictures_more", kind)
        if r:
            self._show(r["picture"], True)

    @handle("p_shadow", "click")
    def p_shadow_click(self, **event_args):
        self._practise("shadow")

    @handle("p_signs", "click")
    def p_signs_click(self, **event_args):
        self._practise("signs")

    @handle("p_weather", "click")
    def p_weather_click(self, **event_args):
        self._practise("weather")
