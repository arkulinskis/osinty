from anvil import *
import anvil.server

from ._anvil_designer import CasesTemplate


class Cases(CasesTemplate):
    """#cases: every shelf of case files. The cabinet (eight files), the season's case of the month, the bias traps and the
    French files, with your status on each, and the way to the newsroom and the picture drills. Server: list_cases."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        d = anvil.server.call("list_cases")
        solved = len([c for c in d["cases"] if c["solved"]])
        self.dom_nodes["closed"].textContent = "%d of %d closed" % (solved, len(d["cases"]))
        self.season_panel.items = d["season"]
        self.cases_panel.items = d["cases"]
        self.bias_panel.items = d["bias"]
        self.french_panel.items = d["french"]
