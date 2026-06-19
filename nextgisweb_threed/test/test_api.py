import pytest

from nextgisweb.resource.test import ResourceAPI

pytestmark = pytest.mark.usefixtures("ngw_resource_defaults", "ngw_auth_administrator")


def test_threed_scene_crud(ngw_webtest_app):
    rapi = ResourceAPI(ngw_webtest_app)

    res_id = rapi.create(
        "threed_scene",
        {
            "threed_scene": {
                "scene_config": {
                    "tilesets": [],
                    "models": [],
                    "camera": {"longitude": 37.6, "latitude": 55.7, "height": 500},
                    "settings": {},
                }
            }
        },
    )

    resp = ngw_webtest_app.get(f"/api/resource/{res_id}")
    assert resp.json["threed_scene"]["scene_config"]["camera"]["longitude"] == 37.6

    resp = ngw_webtest_app.get(f"/api/component/threed/scenes/{res_id}")
    assert resp.json["id"] == res_id

    resp = ngw_webtest_app.get(f"/api/resource/{res_id}/3d/config")
    assert resp.json["camera"]["latitude"] == 55.7

    clone_resp = ngw_webtest_app.post(f"/api/component/threed/scenes/{res_id}/clone", {})
    assert clone_resp.status_code == 200
    assert clone_resp.json["id"] != res_id

    rapi.delete(res_id)
    rapi.delete(clone_resp.json["id"])
