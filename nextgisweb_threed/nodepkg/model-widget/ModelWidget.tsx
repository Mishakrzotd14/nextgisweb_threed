import { observer } from "mobx-react-lite";

import { FileUploaderButton } from "@nextgisweb/file-upload/file-uploader";
import { Form, Select } from "@nextgisweb/gui/antd";
import { gettext } from "@nextgisweb/pyramid/i18n";
import type { EditorWidget } from "@nextgisweb/resource/type";

import type { Store } from "./Store";

export const ModelWidget: EditorWidget<Store> = observer(({ store }) => (
  <Form layout="vertical">
    <Form.Item label={gettext("3D model file (GLB / glTF)")}>
      <FileUploaderButton
        accept=".glb,.gltf"
        onChange={(value) => store.setFile(value ?? null)}
        uploadText={gettext("Upload model")}
      />
    </Form.Item>
    <Form.Item label={gettext("Format")}>
      <Select
        value={store.format}
        onChange={(v) => {
          store.format = v;
          store.dirty = true;
        }}
        options={[
          { value: "glb", label: "GLB" },
          { value: "gltf", label: "glTF" },
        ]}
      />
    </Form.Item>
  </Form>
));

ModelWidget.displayName = "ModelWidget";
ModelWidget.title = gettext("3D Model");
ModelWidget.activateOn = { create: true, update: true };
