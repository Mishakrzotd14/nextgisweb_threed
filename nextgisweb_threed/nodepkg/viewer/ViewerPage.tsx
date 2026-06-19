import { useEffect, useMemo } from "react";

import { Alert, Spin } from "@nextgisweb/gui/antd";
import { gettext } from "@nextgisweb/pyramid/i18n";

import { CesiumViewer } from "./CesiumViewer";
import { ViewerStore } from "./ViewerStore";

import "./ViewerPage.less";

export default function ViewerPage({ id }: { id: number }) {
  const store = useMemo(() => new ViewerStore(id), [id]);

  useEffect(() => {
    store.load();
  }, [store]);

  return (
    <div className="ngw-threed-viewer-page">
      {store.loading && <Spin size="large" fullscreen />}
      {store.error && (
        <Alert type="error" message={gettext("Failed to load 3D scene")} description={store.error} />
      )}
      {store.config && <CesiumViewer config={store.config} />}
    </div>
  );
}
