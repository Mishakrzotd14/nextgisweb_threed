from nextgisweb.env import gettext
from nextgisweb.resource.category import ResourceCategory


class ThreeDCategory(ResourceCategory):
    label = gettext("3D")
    order = 35
