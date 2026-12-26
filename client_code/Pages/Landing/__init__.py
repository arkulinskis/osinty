from anvil import *
import anvil.js

from ._anvil_designer import LandingTemplate
from ... import evidence, lifetime, os_kit, state

# The app's video on the Addanapp YouTube channel (APP_MAKER/youtube/manifest.json), shown in the Watch section.
YT_VIDEO = "4M7kMNajvRQ"
# The step-by-step how-to video (APP_MAKER/youtube/watch_both.py), the second frame in the Watch section.
YT_HOWTO = "doaQqd022yQ"


DOCS = [
    {"id": "fire", "src": "records", "title": "Fire service log: no call to Harbour Street", "short": "Fire service log"},
    {"id": "old", "src": "image", "title": "The same photo, posted in 2021", "short": "Older copy of the photo"},
    {"id": "open", "src": "social", "title": "The baker, 7:10 today: open as usual", "short": "The baker's post"},
    {"id": "smoke", "src": "social", "title": "A neighbour: I smelled smoke", "short": "A neighbour's comment"},
    {"id": "viral", "src": "social", "title": "Viral post: bakery in flames", "short": "The viral post"},
]
GRADES = {"fire": "A2", "old": "B2", "open": "B2", "smoke": "D4", "viral": "E4"}
CLAIMS = [{"id": "no", "text": "There was no fire last night"}, {"id": "photo", "text": "The photo is an old one"}, {"id": "who", "text": "Somebody spread it on purpose"}]
LINKS = {"fire": ["no"], "open": ["no"], "old": ["photo"], "viral": ["who"], "smoke": []}
THREADS = [("viral", "old"), ("smoke", "fire")]


class Landing(LandingTemplate):
    """#landing: the hero is the investigator's evidence board in 3D with an invented example a visitor can take apart: remove
    a document and the conclusions it held go crooked or fall. Below it: what to try without an account, what a case asks,
    the shelves, the Academy, classes, Protect yourself, the code of conduct, questions and the videos. The example isn't
    from any case file, so it gives no answer away."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        me = state.me()
        self.guest_cta.visible = self.band_guest.visible = not me
        self.member_cta.visible = self.band_member.visible = bool(me)
        self.cases_guest.visible, self.cases_member.visible = not me, bool(me)
        self._gone: set = set()
        n = self.dom_nodes
        n["docs"].onclick = anvil.js.report_exceptions(self._doc_click)
        self._draw()
        price = "$%g" % float(lifetime.status().get("price") or 49)
        n["price"].textContent = ("One class of up to 5 students is free. Up to 20 classes of 60, with your own cases: %s once, paid by the instructor. Students never pay." % price
                                  if lifetime.gate_on() else "Free at the moment, for classes of any size up to 60. Students never pay.")
        n["price_faq"].textContent = ("Instructors with more than 5 students, or who set their own cases, pay %s once." % price
                                      if lifetime.gate_on() else "Classes are free at the moment too.")
        self.dom_nodes["yt_cover"].addEventListener("click", self._play)
        self.dom_nodes["yt_cover_howto"].addEventListener("click", self._play_howto)

    def _draw(self):
        n, esc = self.dom_nodes, os_kit.esc
        docs = [d for d in DOCS if d["id"] not in self._gone]
        st = evidence.board_state(docs, CLAIMS, GRADES, LINKS, threads=THREADS, labels={"records": "Records", "image": "Image lab", "social": "Social"})
        self.stage.draw(st, self._pick)
        n["docs"].innerHTML = "".join("<button type='button' class='osn-chip%s' aria-pressed='%s' data-doc='%s'>%s</button>" % (
            "" if d["id"] in self._gone else " on", "false" if d["id"] in self._gone else "true", d["id"], esc(d["short"])) for d in DOCS)
        n["claims"].innerHTML = "".join("<li><span class='osn-word osn-w%d'>%s</span> %s</li>" % (evidence.level(c["strength"]), esc(c["word"]), esc(c["text"])) for c in st["claims"])

    def _toggle(self, doc):
        self._gone = self._gone ^ {doc}
        self._draw()

    def _pick(self, kind, key):
        if kind == "card":
            self._toggle(key)

    def _doc_click(self, event):
        b = event.target.closest("[data-doc]")
        if b:
            doc = str(b.getAttribute("data-doc"))
            self._toggle(doc)
            os_kit.nodes(self.dom_nodes["docs"], "button")[[d["id"] for d in DOCS].index(doc)].focus()

    def _play(self, event):
        """Swap the video's cover for YouTube's player (privacy-enhanced); nothing loads from YouTube before this click."""
        self.dom_nodes["yt_frame"].innerHTML = (
            '<iframe src="https://www.youtube-nocookie.com/embed/' + YT_VIDEO + '?autoplay=1&rel=0&playsinline=1" '
            'title="Osinty video" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen '
            'referrerpolicy="strict-origin-when-cross-origin"></iframe>')


    def _play_howto(self, event):
        """Swap the how-to video's cover for YouTube's player (privacy-enhanced); nothing loads from YouTube before this click."""
        self.dom_nodes["yt_frame_howto"].innerHTML = (
            '<iframe src="https://www.youtube-nocookie.com/embed/' + YT_HOWTO + '?autoplay=1&rel=0&playsinline=1" '
            'title="Osinty how-to video" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen '
            'referrerpolicy="strict-origin-when-cross-origin"></iframe>')