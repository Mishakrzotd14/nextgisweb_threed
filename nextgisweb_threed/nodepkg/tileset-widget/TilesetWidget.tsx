import { observer } from "mobx-react-lite";

import { FileUploaderButton } from "@nextgisweb/file-upload/file-uploader";
import { Form, Input } from "@nextgisweb/gui/antd";
import { gettext } from "@nextgisweb/pyramid/i18n";
import type { EditorWidget } from "@nextgisweb/resource/type";

import type { Store } from "./Store";

export const TilesetWidget: EditorWidget<Store> = observer(({ store }) => (
  <Form layout="vertical">
    <Form.Item label={gettext("3D Tiles archive (ZIP with tileset.json)")}>
      <FileUploaderButton
        accept=".zip"
        onChange={(value) => store.setFile(value ?? null)}
        uploadText={gettext("Upload tileset")}
      />
    </Form.Item>
    <Form.Item label={gettext("Or external tileset URL")}>
      <Input
        value={store.tilesetUrl}
        onChange={(e) => store.setUrl(e.target.value)}
        placeholder="https://..."
      />
    </Form.Item>
  </Form>
));

TilesetWidget.displayName = "TilesetWidget";
TilesetWidget.title = gettext("3D Tileset");
TilesetWidget.activateOn = { create: true, update: true };
