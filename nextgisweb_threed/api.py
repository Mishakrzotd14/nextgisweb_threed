from pathlib import Path

from pyramid.httpexceptions import HTTPBadRequest, HTTPNotFound
from pyramid.response import Response

from msgspec import ValidationError as MsgspecValidationError
from msgspec import convert

from nextgisweb.core.exception import ValidationError
from nextgisweb.env import DBSession
from nextgisweb.pyramid.tomb import UnsafeFileResponse
from nextgisweb.resource import DataScope, Resource, ResourceFactory, ResourceScope
from nextgisweb.resource.composite import CompositeSerializer

from .model import ThreedModel, ThreedScene, ThreedTerrain, ThreedTileset
from .util import scene_to_viewer_config, serialize_resource_list


def _collection_get(cls, request):
    request.require_authenticated()
    resources = [
        obj
        for obj in cls.query().order_by(cls.display_name)
        if obj.has_permission(ResourceScope.read, request.user)
    ]
    return serialize_resource_list(resources)


def _collection_post(cls, request):
    request.require_authenticated()
    request.env.core.check_storage_limit()
    body = request.json_body

    resource_cls = body.get("resource", {}).get("cls", cls.identity)
    if resource_cls != cls.identity:
        raise HTTPBadRequest(json={"message": f"Expected resource class '{cls.identity}'."})

    resource = cls(owner_user=request.user)
    serializer = CompositeSerializer(user=request.user)
    composite = CompositeSerializer.types()
    resource.persist()
    with DBSession.no_autoflush:
        try:
            serializer.deserialize(resource, convert(body, composite.create))
        except MsgspecValidationError as exc:
            raise ValidationError(message=exc.args[0]) from exc

    DBSession.flush()
    request.response.status_code = 201
    return {"id": resource.id}


def _item_get(request):
    request.resource_permission(ResourceScope.read)
    serializer = CompositeSerializer(user=request.user)
    composite = CompositeSerializer.types()
    return serializer.serialize(request.context, composite.read)


def _item_put(cls, request):
    request.resource_permission(ResourceScope.update)
    body = request.json_body
    serializer = CompositeSerializer(user=request.user)
    composite = CompositeSerializer.types()
    with DBSession.no_autoflush:
        serializer.deserialize(request.context, convert(body, composite.update))
    DBSession.flush()
    return {"id": request.context.id}


def _item_delete(request):
    request.resource_permission(ResourceScope.delete)
    request.context.cascade_delete()
    DBSession.flush()
    return Response(status=204)


def scenes_get(request):
    return _collection_get(ThreedScene, request)


def scenes_post(request):
    return _collection_post(ThreedScene, request)


def scene_get(request):
    request.resource_permission(ResourceScope.read)
    return scene_to_viewer_config(request.context, request)


def scene_put(request):
    return _item_put(ThreedScene, request)


def scene_delete(request):
    return _item_delete(request)


def scene_clone(request):
    request.resource_permission(ResourceScope.read)
    obj: ThreedScene = request.context
    body = request.json_body
    parent_id = body.get("parent", {}).get("id", obj.parent_id)
    parent = Resource.filter_by(id=parent_id).one()
    parent.permission(ResourceScope.manage_children)

    clone = obj.clone(
        parent=parent,
        display_name=body.get("display_name", obj.display_name + " (copy)"),
    )
    DBSession.add(clone)
    DBSession.flush()
    return {"id": clone.id}


def models_get(request):
    return _collection_get(ThreedModel, request)


def models_post(request):
    return _collection_post(ThreedModel, request)


def model_get(request):
    return _item_get(request)


def model_put(request):
    return _item_put(ThreedModel, request)


def model_delete(request):
    return _item_delete(request)


def tilesets_get(request):
    return _collection_get(ThreedTileset, request)


def tilesets_post(request):
    return _collection_post(ThreedTileset, request)


def tileset_get(request):
    return _item_get(request)


def tileset_put(request):
    return _item_put(ThreedTileset, request)


def tileset_delete(request):
    return _item_delete(request)


def terrain_get_collection(request):
    return _collection_get(ThreedTerrain, request)


def terrain_post(request):
    return _collection_post(ThreedTerrain, request)


def terrain_get(request):
    return _item_get(request)


def terrain_put(request):
    return _item_put(ThreedTerrain, request)


def terrain_delete(request):
    return _item_delete(request)


def viewer_config(resource, request):
    request.resource_permission(ResourceScope.read)
    if not isinstance(resource, ThreedScene):
        raise HTTPBadRequest(
            json={"message": "3D viewer is available for 3D Scene resources only."}
        )
    return scene_to_viewer_config(resource, request)


def file_download(resource, request):
    request.resource_permission(DataScope.read)

    if isinstance(resource, ThreedModel):
        if resource.fileobj is None:
            raise HTTPNotFound()
        return UnsafeFileResponse(
            resource.fileobj.filename(),
            content_type="model/gltf-binary",
            request=request,
        )

    if isinstance(resource, ThreedTerrain):
        if resource.fileobj is None:
            raise HTTPNotFound()
        return UnsafeFileResponse(
            resource.fileobj.filename(),
            content_type="image/tiff",
            request=request,
        )

    if isinstance(resource, ThreedTileset):
        if resource.fileobj is None:
            raise HTTPNotFound()
        fname = request.matchdict.get("name", "tileset.json")
        path = resource.fileobj.filename()
        if path.is_dir():
            target = path / fname
        else:
            target = Path(path)
        if not target.exists():
            raise HTTPNotFound()
        return UnsafeFileResponse(target, request=request)

    raise HTTPNotFound()


def setup_pyramid(comp, config):
    scene_factory = ResourceFactory(context=ThreedScene)
    model_factory = ResourceFactory(context=ThreedModel)
    tileset_factory = ResourceFactory(context=ThreedTileset)
    terrain_factory = ResourceFactory(context=ThreedTerrain)

    config.add_route("threed.scenes", "/api/component/threed/scenes").get(scenes_get).post(
        scenes_post
    )
    config.add_route("threed.scene", "/api/component/threed/scenes/{id:uint}", factory=scene_factory).get(
        scene_get
    ).put(scene_put).delete(scene_delete)
    config.add_route(
        "threed.scene.clone",
        "/api/component/threed/scenes/{id:uint}/clone",
        factory=scene_factory,
    ).post(scene_clone)

    config.add_route("threed.models", "/api/component/threed/models").get(models_get).post(
        models_post
    )
    config.add_route(
        "threed.model", "/api/component/threed/models/{id:uint}", factory=model_factory
    ).get(model_get).put(model_put).delete(model_delete)

    config.add_route("threed.tilesets", "/api/component/threed/tilesets").get(tilesets_get).post(
        tilesets_post
    )
    config.add_route(
        "threed.tileset", "/api/component/threed/tilesets/{id:uint}", factory=tileset_factory
    ).get(tileset_get).put(tileset_put).delete(tileset_delete)

    config.add_route("threed.terrain", "/api/component/threed/terrain").get(
        terrain_get_collection
    ).post(terrain_post)
    config.add_route(
        "threed.terrain_item", "/api/component/threed/terrain/{id:uint}", factory=terrain_factory
    ).get(terrain_get).put(terrain_put).delete(terrain_delete)

    config.add_route(
        "threed.viewer_config",
        "/api/resource/{id:uint}/3d/config",
        factory=ResourceFactory(context=ThreedScene),
    ).get(viewer_config)

    config.add_view(
        file_download,
        route_name="resource.file_download",
        context=ThreedModel,
        request_method="GET",
    )
    config.add_view(
        file_download,
        route_name="resource.file_download",
        context=ThreedTerrain,
        request_method="GET",
    )
    config.add_view(
        file_download,
        route_name="resource.file_download",
        context=ThreedTileset,
        request_method="GET",
    )
