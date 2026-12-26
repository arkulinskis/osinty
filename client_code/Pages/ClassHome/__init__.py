from anvil import *
import anvil.server

from ._anvil_designer import ClassHomeTemplate
from ... import lifetime, router, state


class ClassHome(ClassHomeTemplate):
    """#class: the classroom's front door. Guests read what it is; students join with a code (#class/join/CODE fills it in)
    and find their tasks and marks; instructors open or make a class. Server: Classroom.py (my_classes, join_class,
    create_class). A class's console is Pages/ClassConsole (#class/<id>)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        me = state.me()
        self.member_part.visible = bool(me)
        self.guest_part.visible = not me
        code = args[1] if len(args) > 1 and args[0] == "join" else ""
        for b, k in ((self.code_box, 12), (self.name_box, 40), (self.class_box, 60)):
            state.set_control_attr(b, "maxlength", k)
        state.set_control_attr(self.code_box, "autocomplete", "off")
        self._code = code
        self.guest_join.visible = bool(code)
        self.code_box.text = code
        if me:
            self.reload()
            if code:
                state.focus(self.name_box)

    def reload(self):
        d = anvil.server.call("my_classes")
        self.attend_panel.items = [dict(c, criteria=d["criteria"], host=self) for c in d["attending"]]
        self.teach_panel.items = d["teaching"]
        self.teach_list.visible = bool(d["teaching"])
        lim = d["limits"]
        self.price_line.visible = not lim["open"]

    @handle("join_button", "click")
    def join_button_click(self, **event_args):
        r = state.call("join_class", self.code_box.text or "", self.name_box.text or "")
        if r:
            state.toast("You're in: %s." % r["name"], "ok")
            self.code_box.text = self.name_box.text = ""
            router.replace("class")
            self.reload()

    @handle("name_box", "pressed_enter")
    def name_box_pressed_enter(self, **event_args):
        self.join_button_click()

    @handle("create_button", "click")
    def create_button_click(self, **event_args):
        r = anvil.server.call("create_class", self.class_box.text or "")
        if r.get("ok"):
            router.go("class", r["id"])
        elif r.get("upgrade"):
            lifetime.offer("More classes")
        else:
            state.toast(r["error"], "error")

    @handle("class_box", "pressed_enter")
    def class_box_pressed_enter(self, **event_args):
        self.create_button_click()

    @handle("signup_button", "click")
    def signup_button_click(self, **event_args):
        router.remember_after(router.href("class", *(("join", self._code) if self._code else ())))
        router.go("auth", "signup")

    @handle("signin_button", "click")
    def signin_button_click(self, **event_args):
        router.remember_after(router.href("class", *(("join", self._code) if self._code else ())))
        router.go("auth")

    def price_click(self, event):
        lifetime.offer("More classes and your own cases")
