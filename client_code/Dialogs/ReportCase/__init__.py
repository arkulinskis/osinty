from anvil import *

from ._anvil_designer import ReportCaseTemplate
from ... import state


class ReportCase(ReportCaseTemplate):
    """A student reports a case their instructor wrote. Closes with {reason, details} or None."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.reason_box.items = [("It seems to be about a real person or place", "real"), ("It could hurt or mock someone", "hurt"), ("Something else", "other")]
        state.set_control_attr(self.details_box, "maxlength", 600)

    @handle("cancel_button", "click")
    def cancel_button_click(self, **event_args):
        self.raise_event("x-close-alert", value=None)

    @handle("send_button", "click")
    def send_button_click(self, **event_args):
        self.raise_event("x-close-alert", value={"reason": self.reason_box.selected_value, "details": self.details_box.text or ""})
