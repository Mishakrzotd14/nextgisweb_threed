/** @plugin */
import { route } from "@nextgisweb/pyramid/api";
import { gettext } from "@nextgisweb/pyramid/i18n";
import { registerResourceAction } from "@nextgisweb/resource/resource-section/registry";

import View3DIcon from "@nextgisweb/icon/mdi/rotate-3d-variant";
import CloneIcon from "@nextgisweb/icon/mdi/content-copy";

registerResourceAction(COMP_ID, {
  key: "view-3d",
  icon: <View3DIcon />,
  label: gettext("Open 3D viewer"),
  menu: { order: 0, group: "extra" },
  condition: (it) => it.get("resource.cls") === "threed_scene",
  attributes: [["resource.has_permission", "resource.read"]],
  href: (it) => route("threed.display", it.id).url(),
  target: "_blank",
});

registerResourceAction(COMP_ID, {
  key: "clone-scene",
  icon: <CloneIcon />,
  label: gettext("Clone scene"),
  menu: { order: 10, group: "resource" },
  condition: (it) => it.get("resource.cls") === "threed_scene",
  attributes: [["resource.has_permission", "resource.read"]],
  run: async ({ item, messageApi }) => {
    const res = await fetch(route("threed.scene.clone", item.id).url(), {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({}),
      credentials: "same-origin",
    });
    if (!res.ok) {
      messageApi.error(gettext("Failed to clone scene"));
      return;
    }
    const data = await res.json();
    window.location.assign(`/resource/${data.id}`);
  },
});
