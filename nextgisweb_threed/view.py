from nextgisweb.env import gettext
from nextgisweb.gui import react_renderer
from nextgisweb.jsrealm import jsentry
from nextgisweb.resource import ResourceFactory, ResourceScope, Widget
from nextgisweb.resource.view import resource_sections

from .model import ThreedModel, ThreedScene, ThreedTerrain, ThreedTileset


class ThreedSceneWidget(Widget):
    resource = ThreedScene
    operation = ("create", "update")
    amdmod = jsentry("@nextgisweb/threed/scene-widget")


class ThreedTilesetWidget(Widget):
    resource = ThreedTileset
    operation = ("create", "update")
    amdmod = jsentry("@nextgisweb/threed/tileset-widget")


class ThreedModelWidget(Widget):
    resource = ThreedModel
    operation = ("create", "update")
    amdmod = jsentry("@nextgisweb/threed/model-widget")


class ThreedTerrainWidget(Widget):
    resource = ThreedTerrain
    operation = ("create", "update")
    amdmod = jsentry("@nextgisweb/threed/terrain-widget")


@resource_sections("@nextgisweb/threed/resource-section")
def resource_section(obj, **kwargs):
    return isinstance(obj, ThreedScene)


def display_view(request, **kwargs):
    request.resource_permission(ResourceScope.read)
    obj = request.context
    title = obj.title if obj.title else obj.display_name
    return dict(
        obj=obj,
        title=title,
        header=title,
        props=dict(id=obj.id),
        adaptive=True,
        **kwargs,
    )


@react_renderer("@nextgisweb/threed/viewer")
def display(request):
    return display_view(
        request,
        layout_mode="headerOnly",
        hide_resource_filter=True,
        hide_menu=True,
    )


def setup_pyramid(comp, config):
    resource_factory = ResourceFactory(context=ThreedScene)

    config.add_route(
        "threed.display",
        r"/resource/{id:uint}/3d",
        factory=resource_factory,
        get=display,
    )
