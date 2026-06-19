import sqlalchemy as sa
import sqlalchemy.orm as orm
from msgspec import UNSET, UnsetType
from typing import List, Optional

from nextgisweb.env import DBSession, gettext
from nextgisweb.lib.saext import Msgspec

from nextgisweb.core.exception import InsufficientPermissions, ValidationError
from nextgisweb.file_storage import FileObj
from nextgisweb.file_upload import FileUploadRef
from nextgisweb.resource import (
    DataScope,
    Resource,
    ResourceGroup,
    ResourceScope,
    SAttribute,
    SColumn,
    Serializer,
)

from .category import ThreeDCategory
from .schema import ModelMetadata, SceneConfig, TerrainConfig, TilesetMetadata

SUPPORTED_MODEL_FORMATS = frozenset({"glb", "gltf"})
SUPPORTED_TILESET_FORMATS = frozenset({"3dtiles", "3d-tiles"})
SUPPORTED_TERRAIN_FORMATS = frozenset({"geotiff", "tif", "tiff", "dem"})


class ThreedTerrain(Resource):
    identity = "threed_terrain"
    cls_display_name = gettext("Terrain")
    cls_category = ThreeDCategory

    __scope__ = DataScope

    fileobj_id = sa.Column(sa.ForeignKey(FileObj.id), nullable=True)
    config = sa.Column(Msgspec(TerrainConfig), nullable=False, server_default="{}")

    fileobj = orm.relationship(FileObj, cascade="all")

    @classmethod
    def check_parent(cls, parent):
        return isinstance(parent, ResourceGroup)


class ThreedTileset(Resource):
    identity = "threed_tileset"
    cls_display_name = gettext("3D Tileset")
    cls_category = ThreeDCategory

    __scope__ = DataScope

    fileobj_id = sa.Column(sa.ForeignKey(FileObj.id), nullable=True)
    tileset_url = sa.Column(sa.Unicode, nullable=True)
    metadata_ = sa.Column("metadata", Msgspec(TilesetMetadata), nullable=False, server_default="{}")

    fileobj = orm.relationship(FileObj, cascade="all")

    @classmethod
    def check_parent(cls, parent):
        return isinstance(parent, ResourceGroup)


class ThreedModel(Resource):
    identity = "threed_model"
    cls_display_name = gettext("3D Model")
    cls_category = ThreeDCategory

    __scope__ = DataScope

    fileobj_id = sa.Column(sa.ForeignKey(FileObj.id), nullable=True)
    metadata_ = sa.Column("metadata", Msgspec(ModelMetadata), nullable=False, server_default="{}")

    fileobj = orm.relationship(FileObj, cascade="all")

    @classmethod
    def check_parent(cls, parent):
        return isinstance(parent, ResourceGroup)


class ThreedScene(Resource):
    identity = "threed_scene"
    cls_display_name = gettext("3D Scene")
    cls_category = ThreeDCategory

    __scope__ = DataScope

    terrain_id = sa.Column(sa.ForeignKey(ThreedTerrain.id), nullable=True)
    config = sa.Column(Msgspec(SceneConfig), nullable=False, server_default="{}")

    terrain = orm.relationship(ThreedTerrain, foreign_keys=terrain_id)

    @classmethod
    def check_parent(cls, parent):
        return isinstance(parent, ResourceGroup)

    def clone(self, *, parent, display_name=None):
        clone = ThreedScene(
            parent=parent,
            display_name=display_name or self.display_name,
            terrain_id=self.terrain_id,
            config=self.config,
        )
        return clone


def _validate_resource_refs(ids: List[int], cls, user):
    for rid in ids:
        obj = cls.filter_by(id=rid).one_or_none()
        if obj is None:
            raise ValidationError(message=gettext("Resource not found: {}").format(rid))
        if not obj.has_permission(ResourceScope.read, user):
            raise InsufficientPermissions()


class FileUploadAttr(SAttribute):
    def __init__(self, *, attr="fileobj", read=None, write=None):
        super().__init__(read=read, write=write)
        self._attr = attr

    def set(self, srlzr: Serializer, value: FileUploadRef, *, create: bool):
        setattr(srlzr.obj, self._attr, value().to_fileobj())


class SceneConfigAttr(SAttribute):
    def get(self, srlzr: Serializer) -> dict:
        cfg = srlzr.obj.config
        return dict(
            terrain_id=cfg.terrain_id if cfg.terrain_id is not None else srlzr.obj.terrain_id,
            tilesets=list(cfg.tilesets),
            models=list(cfg.models),
            camera=dict(
                longitude=cfg.camera.longitude,
                latitude=cfg.camera.latitude,
                height=cfg.camera.height,
                heading=cfg.camera.heading,
                pitch=cfg.camera.pitch,
                roll=cfg.camera.roll,
            ),
            settings=dict(
                terrain_exaggeration=cfg.settings.terrain_exaggeration,
                enable_lighting=cfg.settings.enable_lighting,
                enable_shadows=cfg.settings.enable_shadows,
                background_color=cfg.settings.background_color,
                extra=dict(cfg.settings.extra),
            ),
        )

    def set(self, srlzr: Serializer, value: dict, *, create: bool):
        user = srlzr.user
        terrain_id = value.get("terrain_id")
        tilesets = value.get("tilesets", [])
        models = value.get("models", [])

        if terrain_id is not None:
            terrain = ThreedTerrain.filter_by(id=terrain_id).one_or_none()
            if terrain is None:
                raise ValidationError(message=gettext("Terrain resource not found."))
            if not terrain.has_permission(ResourceScope.read, user):
                raise InsufficientPermissions()
            srlzr.obj.terrain_id = terrain_id
        elif "terrain_id" in value:
            srlzr.obj.terrain_id = None

        _validate_resource_refs(tilesets, ThreedTileset, user)
        _validate_resource_refs(models, ThreedModel, user)

        camera_data = value.get("camera", {})
        settings_data = value.get("settings", {})

        from .schema import SceneCamera, SceneConfig, SceneSettings

        srlzr.obj.config = SceneConfig(
            terrain_id=terrain_id,
            tilesets=tilesets,
            models=models,
            camera=SceneCamera(**camera_data) if camera_data else SceneCamera(),
            settings=SceneSettings(**settings_data) if settings_data else SceneSettings(),
        )


class MetadataAttr(SAttribute):
    def __init__(self, *, struct_cls, column_attr="metadata_", read=None, write=None):
        super().__init__(read=read, write=write)
        self._struct_cls = struct_cls
        self._column_attr = column_attr

    def get(self, srlzr: Serializer) -> dict:
        val = getattr(srlzr.obj, self._column_attr)
        return {k: getattr(val, k) for k in val.__struct_fields__}

    def set(self, srlzr: Serializer, value: dict, *, create: bool):
        current = getattr(srlzr.obj, self._column_attr)
        merged = {k: getattr(current, k) for k in current.__struct_fields__}
        merged.update(value)
        setattr(srlzr.obj, self._column_attr, self._struct_cls(**merged))


class ThreedSceneSerializer(Serializer, resource=ThreedScene):
    scene_config = SceneConfigAttr(read=DataScope.read, write=ResourceScope.update)
    terrain_id = SColumn(read=ResourceScope.read, write=ResourceScope.update)


class ThreedTerrainSerializer(Serializer, resource=ThreedTerrain):
    file_upload = FileUploadAttr(write=ResourceScope.update)
    config = MetadataAttr(
        struct_cls=TerrainConfig,
        read=DataScope.read,
        write=ResourceScope.update,
    )


class ThreedTilesetSerializer(Serializer, resource=ThreedTileset):
    file_upload = FileUploadAttr(write=ResourceScope.update)
    tileset_url = SColumn(read=DataScope.read, write=ResourceScope.update)
    metadata = MetadataAttr(
        struct_cls=TilesetMetadata,
        column_attr="metadata_",
        read=DataScope.read,
        write=ResourceScope.update,
    )


class ThreedModelSerializer(Serializer, resource=ThreedModel):
    file_upload = FileUploadAttr(write=ResourceScope.update)
    metadata = MetadataAttr(
        struct_cls=ModelMetadata,
        column_attr="metadata_",
        read=DataScope.read,
        write=ResourceScope.update,
    )


DataScope.read.require(DataScope.read, attr="parent", cls=ThreedScene)
DataScope.read.require(DataScope.read, attr="parent", cls=ThreedTileset)
DataScope.read.require(DataScope.read, attr="parent", cls=ThreedModel)
DataScope.read.require(DataScope.read, attr="parent", cls=ThreedTerrain)

DataScope.read.require(
    ResourceScope.read,
    attr="terrain",
    attr_empty=True,
    cls=ThreedScene,
)
