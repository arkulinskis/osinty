import json

from anvil import *
import anvil.js
from anvil.js import window

from ._anvil_designer import BoardStageTemplate


class BoardStage(BoardStageTemplate):
    """The evidence board in 3D (theme/assets/os-nd.js). draw(state, pick) shows a state from evidence.board_state();
    pick(kind, id) hears a click on a card or a conclusion. Without WebGL the flat drawing stays. The page around it always
    says the same in words."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self._board = None
        self._pick = None

    def draw(self, state, pick=None):
        self._pick = pick
        text = json.dumps(state)
        self.dom_nodes["stage"].style.setProperty("--osn-n", str(max(1, len(state["cards"]))))
        if self._board is None:
            if window.get("OSND") is None:  # the deferred script isn't there yet
                window.setTimeout(anvil.js.report_exceptions(lambda: self.draw(state, pick)), 120)
                return
            self._board = window.OSND.board(self.dom_nodes["stage"], text, anvil.js.report_exceptions(self._picked))
        else:
            self._board.update(text)

    def _picked(self, kind, key):
        if self._pick:
            self._pick(str(kind), str(key))

    @handle("", "hide")
    def form_hide(self, **event_args):
        if self._board is not None:
            self._board.dispose()
            self._board = None
