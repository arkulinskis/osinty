from anvil import *
import anvil.js
from anvil.js import window

from ._anvil_designer import ProtectTemplate
from ... import os_kit, state

KEY = "os-protect"
TRACES = [  # (id, question, what it can give away, how to lower it)
    ("login", "Logged in to your own account", "Your name. Some services list who looked at a profile.", "Log out, or use a separate browser profile with no personal accounts in it."),
    ("tap", "One tap away from liking or following", "Your account, with a notification that can't be called back.", "Read while logged out, where the button does nothing."),
    ("home", "On your home or office connection", "Your network address, which can point to your town or your employer.", "Ask your organisation for a research connection. A private window doesn't hide this."),
    ("browser", "In the browser you use for everything", "Cookies and a familiar browser, so visits can be tied together.", "Keep one clean browser profile for research and close it after each job."),
    ("open", "Opening links or files somebody sent you", "The moment you opened it, and sometimes your address.", "Open unknown links on a separate device or not at all, and never files."),
]
STEPS = [
    ("search", "Search your own name, your usernames and your phone number while logged out. Write down what you didn't expect."),
    ("old", "Close accounts you no longer use. Old profiles say the most."),
    ("names", "Use a different username where you don't want accounts to be linked."),
    ("photos", "Check your public photos for house numbers, views from a window, school badges and mail. Switch off location for the camera."),
    ("lists", "Make friend lists, tags and past posts private. Ask family not to tag places live."),
    ("login2", "Turn on two-step sign-in and a password manager, starting with your email."),
    ("remove", "Ask sites to remove your address and phone number, then note the date. Entries come back."),
    ("again", "Set a reminder to do this again in three months."),
]


class Protect(ProtectTemplate):
    """#protect: lower your own traces and exposure. First of all a way out and specialised help for someone who is being
    stalked; then the traces a researcher leaves, a check of your own exposure (ticks stay in this browser) and a short
    quiz. It never explains how to find somebody."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        n = self.dom_nodes
        try:
            self.saved = [x for x in str(state.store_get(KEY, "") or "").split(",") if x]
        except Exception:
            self.saved = []
        n["traces"].innerHTML = "".join("<label class='osn-tick'><input type='checkbox' value='%s'><span>%s</span></label>" % (t[0], t[1]) for t in TRACES)
        n["steps"].innerHTML = "".join("<label class='osn-tick'><input type='checkbox' value='%s'%s><span>%s</span></label>" % (s[0], " checked" if s[0] in self.saved else "", s[1]) for s in STEPS)
        n["traces"].onchange = anvil.js.report_exceptions(self._traces)
        n["steps"].onchange = anvil.js.report_exceptions(self._steps)
        self._traces(None)
        self._steps(None)
        self.quiz.open("protect")

    def _ticked(self, node):
        return [str(x.value) for x in os_kit.nodes(node, "input") if x.checked]

    def _traces(self, event):
        on = self._ticked(self.dom_nodes["traces"])
        self.dom_nodes["given"].innerHTML = "".join("<li><b>%s</b> %s</li>" % (t[2], t[3]) for t in TRACES if t[0] in on) or "<li>Tick what is true when you do research. Nothing you tick is sent anywhere.</li>"

    def _steps(self, event):
        on = self._ticked(self.dom_nodes["steps"])
        if event is not None:
            state.store_set(KEY, ",".join(on))
        self.dom_nodes["count"].textContent = "%d of %d done" % (len(on), len(STEPS))
        self.clear_button.visible = bool(on)

    @handle("clear_button", "click")
    def clear_button_click(self, **event_args):
        for x in os_kit.nodes(self.dom_nodes["steps"], "input"):
            x.checked = False
        state.store_set(KEY, "")
        self._steps(None)

    def leave_click(self, event):
        """Leave at once: a harmless page replaces this one, so the Back button doesn't return here."""
        window.location.replace("https://www.wikipedia.org/")
