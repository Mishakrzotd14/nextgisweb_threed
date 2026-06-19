import { observer } from "mobx-react-lite";

import { Form, Input, InputNumber } from "@nextgisweb/gui/antd";
import { gettext } from "@nextgisweb/pyramid/i18n";
import type { EditorWidget } from "@nextgisweb/resource/type";

import type { Store } from "./Store";

export const SceneWidget: EditorWidget<Store> = observer(({ store }) => {
  const { config } = store;

  return (
    <Form layout="vertical">
      <Form.Item label={gettext("Terrain resource ID")}>
        <InputNumber
          style={{ width: "100%" }}
          value={config.terrain_id ?? undefined}
          onChange={(v) => store.setTerrainId(v ?? null)}
        />
      </Form.Item>
      <Form.Item label={gettext("Tileset resource IDs (comma-separated)")}>
        <Input
          value={config.tilesets.join(", ")}
          onChange={(e) => {
            const ids = e.target.value
              .split(",")
              .map((s) => parseInt(s.trim(), 10))
              .filter((n) => !Number.isNaN(n));
            store.setIds("tilesets", ids);
          }}
        />
      </Form.Item>
      <Form.Item label={gettext("Model resource IDs (comma-separated)")}>
        <Input
          value={config.models.join(", ")}
          onChange={(e) => {
            const ids = e.target.value
              .split(",")
              .map((s) => parseInt(s.trim(), 10))
              .filter((n) => !Number.isNaN(n));
            store.setIds("models", ids);
          }}
        />
      </Form.Item>
      <Form.Item label={gettext("Camera longitude")}>
        <InputNumber
          style={{ width: "100%" }}
          value={config.camera.longitude}
          onChange={(v) =>
            store.setConfig({
              ...config,
              camera: { ...config.camera, longitude: v ?? 0 },
            })
          }
        />
      </Form.Item>
      <Form.Item label={gettext("Camera latitude")}>
        <InputNumber
          style={{ width: "100%" }}
          value={config.camera.latitude}
          onChange={(v) =>
            store.setConfig({
              ...config,
              camera: { ...config.camera, latitude: v ?? 0 },
            })
          }
        />
      </Form.Item>
      <Form.Item label={gettext("Camera height")}>
        <InputNumber
          style={{ width: "100%" }}
          value={config.camera.height}
          onChange={(v) =>
            store.setConfig({
              ...config,
              camera: { ...config.camera, height: v ?? 0 },
            })
          }
        />
      </Form.Item>
    </Form>
  );
});

SceneWidget.displayName = "SceneWidget";
SceneWidget.title = gettext("3D Scene");
SceneWidget.activateOn = { create: true };
