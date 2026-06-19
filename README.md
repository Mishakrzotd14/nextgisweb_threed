# NextGIS Web 3D Extension (`nextgisweb_threed`)

Independent NextGIS Web component package providing 3D scenes, terrain, models,
tilesets, and a CesiumJS viewer.

## Architecture Analysis

### Package discovery

The package registers via setuptools entry point group `nextgisweb.packages`:

```python
entry_points = {
    "nextgisweb.packages": [
        "nextgisweb_threed = nextgisweb:single_component",
    ],
}
```

At runtime `PkgInfo.scan()` reads all installed packages. `single_component()` maps
`nextgisweb_threed` → component identity `threed`, Python module `nextgisweb_threed`.

### Component registration

Importing `nextgisweb_threed/component.py` defines `ThreedComponent(Component)`.
`ComponentMeta` auto-registers the class in `Component.registry` when the module
is loaded during `Env.load_all()`.

`ThreedComponent.setup_pyramid()` wires Pyramid routes and views — the official
extension hook used by `nextgisweb_qgis`, `nextgisweb_file_bucket`, etc.

### Why no core modifications are required

| Concern | Extension point used |
|---------|---------------------|
| Package discovery | `nextgisweb.packages` entry point |
| Component lifecycle | `Component` subclass in `component.py` |
| Resources | `Resource` subclass + `ResourceMeta` auto-registration |
| Serializers | `Serializer` subclass with `resource=` |
| Permissions | `ResourceScope`, `DataScope`, `has_permission()` |
| File storage | `FileUpload` → `FileObj` via core `/api/component/file_upload/` |
| Resource CRUD | Core `CompositeSerializer` + `/api/resource/` |
| Frontend widgets | `Widget` + `jsentry()` |
| Viewer page | `@react_renderer()` + Pyramid route |
| Icons | `icon/resource/{identity}.svg` (webpack sprite) |
| DB migrations | Component `migration/` + SQLAlchemy `InitialMigration` |

### Submodule update resilience

The package depends only on **stable public extension APIs** documented by existing
extension packages. No monkey-patching, no core overrides. Future NGW updates affect
this package only if extension contracts change (same risk as `nextgisweb_qgis`).

## Naming Convention Analysis

| Layer | Convention | This package |
|-------|-----------|--------------|
| Git / pip name | `nextgisweb_{feature}` | `nextgisweb_threed` |
| Component id | strip `nextgisweb_` prefix | `threed` |
| npm scope | `@nextgisweb/{kebab}` | `@nextgisweb/threed` |
| Resource identity | `{component}_{type}` snake_case | `threed_scene`, `threed_tileset`, … |
| DB table | same as `identity` | `threed_scene`, … |
| Component class | `{Identity}Component` | `ThreedComponent` |
| API prefix | `/api/component/{component}/` | `/api/component/threed/` |

**Recommended name: `nextgisweb_threed`** (not `nextgisweb_3d`) because SQL table /
resource identities must not start with a digit; `threed` matches official
"NextGIS Web 3D" branding.

## Directory Structure

```
nextgisweb_threed/
├── setup.py
├── VERSION
├── docker.py
├── README.md
└── nextgisweb_threed/
    ├── component.py          # ThreedComponent
    ├── model.py              # Resources + serializers
    ├── api.py                # REST API
    ├── view.py               # Widgets, viewer route
    ├── schema.py             # msgspec structs
    ├── category.py           # ThreeDCategory
    ├── util.py
    ├── icon/resource/*.svg
    ├── migration/
    ├── locale/
    ├── nodepkg/              # TypeScript / React / CesiumJS
    └── test/
```

## Resource Types

| Class | identity | Description |
|-------|----------|-------------|
| `ThreedScene` | `threed_scene` | 3D scene composition |
| `ThreedTileset` | `threed_tileset` | 3D Tiles (ZIP or URL) |
| `ThreedModel` | `threed_model` | glTF / GLB model |
| `ThreedTerrain` | `threed_terrain` | DEM GeoTIFF terrain |

## REST API

| Method | Endpoint |
|--------|----------|
| GET/POST | `/api/component/threed/scenes` |
| GET/PUT/DELETE | `/api/component/threed/scenes/{id}` |
| POST | `/api/component/threed/scenes/{id}/clone` |
| GET/POST | `/api/component/threed/models` |
| GET/PUT/DELETE | `/api/component/threed/models/{id}` |
| GET/POST | `/api/component/threed/tilesets` |
| GET/PUT/DELETE | `/api/component/threed/tilesets/{id}` |
| GET/POST | `/api/component/threed/terrain` |
| GET/PUT/DELETE | `/api/component/threed/terrain/{id}` |
| GET | `/api/resource/{id}/3d/config` |

Viewer page: `/resource/{id}/3d`

## Installation

### As Git submodule (recommended)

```bash
git submodule add https://github.com/YOUR_ORG/nextgisweb_threed.git package/nextgisweb_threed
```

Add to `crater.yaml`:

```yaml
package:
  nextgisweb_threed:
```

Add to Docker `pip install`:

```dockerfile
--editable $CRATER_ROOT/package/nextgisweb_threed \
```

Add to `NGWDOCKER_PACKAGES` env var.

### Development

```bash
cd package/nextgisweb_threed
pip install -e .
cd ../nextgisweb
nextgisweb jsrealm install --build
nextgisweb migration upgrade
```

Enable component in `config.ini` (enabled by default when package is installed).

## Supported Formats

| Format | Status | Resource |
|--------|--------|----------|
| GLB / glTF | Required | `threed_model` |
| 3D Tiles | Required | `threed_tileset` |
| GeoTIFF DEM | Required | `threed_terrain` |
| GeoJSON | Planned | scene overlay |
| LAS/LAZ/IFC | Optional | future |

## Development Roadmap

1. **v0.1** (current) — resources, API, basic Cesium viewer, file upload
2. **v0.2** — resource picker UI for scene composition; GeoJSON overlays
3. **v0.3** — custom GeoTIFF terrain provider in Cesium; DEM processing
4. **v0.4** — LAS/LAZ point clouds; IFC via external converter
5. **v0.5** — scene import/export; tiling pipeline for large models
6. **v1.0** — production hardening, i18n, comprehensive test suite

## License

Same as NextGIS Web ecosystem (see LICENSE).
