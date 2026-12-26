from anvil import *

from ._anvil_designer import ClassTeachingTemplate
from ... import router, state


class ClassTeaching(ClassTeachingTemplate):
    """A class I teach. item = an entry of my_classes()["teaching"]."""

    def __init__(self, **properties):
        super().__init__(**properties)
        c, n = self.item, self.dom_nodes
        n["name"].textContent = c["name"]
        n["meta"].textContent = "%s, %s, code %s" % (state.plural(c["students"], "student"), state.plural(c["tasks"], "task"), c["code"])
        state.set_attr(self.link, "href", router.href("class", c["id"]))
