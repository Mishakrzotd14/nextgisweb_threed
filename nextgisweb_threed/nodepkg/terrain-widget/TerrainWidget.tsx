import { observer } from "mobx-react-lite";

import { FileUploaderButton } from "@nextgisweb/file-upload/file-uploader";
import { Form, InputNumber } from "@nextgisweb/gui/antd";
import { gettext } from "@nextgisweb/pyramid/i18n";
import type { EditorWidget } from "@nextgisweb/resource/type";

import type { Store } from "./Store";

export const TerrainWidget: EditorWidget<Store> = observer(({ store }) => (
  <Form layout="vertical">
    <Form.Item label={gettext("DEM GeoTIFF")}>
      <FileUploaderButton
        accept=".tif,.tiff,.geotiff,.dem"
        onChange={(value) => store.setFile(value ?? null)}
        uploadText={gettext("Upload terrain")}
      />
    </Form.Item>
    <Form.Item label={gettext("Vertical exaggeration")}>
      <InputNumber
        min={0.1}
        max={100}
        step={0.1}
        style={{ width: "100%" }}
        value={store.verticalExaggeration}
        onChange={(v) => {
          store.verticalExaggeration = v ?? 1;
          store.dirty = true;
        }}
      />
    </Form.Item>
  </Form>
));

TerrainWidget.displayName = "TerrainWidget";
TerrainWidget.title = gettext("Terrain");
TerrainWidget.activateOn = { create: true, update: true };
