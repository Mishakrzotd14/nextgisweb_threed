from typing import Any, Dict, List, Optional

from msgspec import Struct


class SceneCamera(Struct, kw_only=True, omit_defaults=True):
    longitude: float = 0.0
    latitude: float = 0.0
    height: float = 1000.0
    heading: float = 0.0
    pitch: float = -45.0
    roll: float = 0.0


class SceneSettings(Struct, kw_only=True, omit_defaults=True):
    terrain_exaggeration: float = 1.0
    enable_lighting: bool = True
    enable_shadows: bool = False
    background_color: Optional[str] = None
    extra: Dict[str, Any] = {}


class SceneConfig(Struct, kw_only=True, omit_defaults=True):
    terrain_id: Optional[int] = None
    tilesets: List[int] = []
    models: List[int] = []
    camera: SceneCamera = SceneCamera()
    settings: SceneSettings = SceneSettings()


class TerrainConfig(Struct, kw_only=True, omit_defaults=True):
    vertical_exaggeration: float = 1.0
    minimum_height: Optional[float] = None
    maximum_height: Optional[float] = None
    water_mask: bool = False


class TilesetMetadata(Struct, kw_only=True, omit_defaults=True):
    format: str = "3dtiles"
    geometric_error: Optional[float] = None
    source_crs: Optional[str] = None
    extra: Dict[str, Any] = {}


class ModelMetadata(Struct, kw_only=True, omit_defaults=True):
    format: str = "glb"
    scale: float = 1.0
    longitude: Optional[float] = None
    latitude: Optional[float] = None
    height: Optional[float] = None
    heading: Optional[float] = None
    pitch: Optional[float] = None
    roll: Optional[float] = None
    extra: Dict[str, Any] = {}
