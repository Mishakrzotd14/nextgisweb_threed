from typing import Any, List

from .model import ThreedModel, ThreedScene, ThreedTerrain, ThreedTileset


def serialize_resource_list(resources) -> List[dict]:
    result = []
    for obj in resources:
        result.append(
            {
                "id": obj.id,
                "display_name": obj.display_name,
                "cls": obj.cls,
                "parent_id": obj.parent_id,
            }
        )
    return result


def _model_url(request, obj: ThreedModel) -> str | None:
    if obj.fileobj is None:
        return None
    return request.route_url("resource.file_download", id=obj.id, name="model")


def _tileset_url(request, obj: ThreedTileset) -> str | None:
    if obj.tileset_url:
        return obj.tileset_url
    if obj.fileobj is None:
        return None
    return request.route_url("resource.file_download", id=obj.id, name="tileset.json")


def _terrain_url(request, obj: ThreedTerrain) -> str | None:
    if obj.fileobj is None:
        return None
    return request.route_url("resource.file_download", id=obj.id, name="terrain")


def scene_to_viewer_config(scene: ThreedScene, request=None) -> dict[str, Any]:
    cfg = scene.config
    terrain_id = scene.terrain_id or cfg.terrain_id

    terrain = None
    if terrain_id is not None:
        terrain_obj = ThreedTerrain.filter_by(id=terrain_id).one_or_none()
        if terrain_obj is not None:
            terrain = {
                "id": terrain_obj.id,
                "display_name": terrain_obj.display_name,
                "config": {
                    k: getattr(terrain_obj.config, k)
                    for k in terrain_obj.config.__struct_fields__
                },
            }
            if request is not None:
                terrain["url"] = _terrain_url(request, terrain_obj)

    tilesets = []
    for tid in cfg.tilesets:
        ts = ThreedTileset.filter_by(id=tid).one_or_none()
        if ts is None:
            continue
        entry: dict[str, Any] = {
            "id": ts.id,
            "display_name": ts.display_name,
            "metadata": {k: getattr(ts.metadata_, k) for k in ts.metadata_.__struct_fields__},
        }
        if request is not None:
            entry["url"] = _tileset_url(request, ts)
        tilesets.append(entry)

    models = []
    for mid in cfg.models:
        m = ThreedModel.filter_by(id=mid).one_or_none()
        if m is None:
            continue
        entry = {
            "id": m.id,
            "display_name": m.display_name,
            "metadata": {k: getattr(m.metadata_, k) for k in m.metadata_.__struct_fields__},
        }
        if request is not None:
            entry["url"] = _model_url(request, m)
        models.append(entry)

    return {
        "id": scene.id,
        "display_name": scene.display_name,
        "terrain_id": terrain_id,
        "terrain": terrain,
        "tilesets": tilesets,
        "models": models,
        "camera": {
            "longitude": cfg.camera.longitude,
            "latitude": cfg.camera.latitude,
            "height": cfg.camera.height,
            "heading": cfg.camera.heading,
            "pitch": cfg.camera.pitch,
            "roll": cfg.camera.roll,
        },
        "settings": {
            "terrain_exaggeration": cfg.settings.terrain_exaggeration,
            "enable_lighting": cfg.settings.enable_lighting,
            "enable_shadows": cfg.settings.enable_shadows,
            "background_color": cfg.settings.background_color,
            "extra": dict(cfg.settings.extra),
        },
    }
