import { useEffect, useRef } from "react";

import type { ViewerSceneConfig } from "./type";

import "cesium/Build/Cesium/Widgets/widgets.css";
import "./CesiumViewer.less";

interface CesiumViewerProps {
  config: ViewerSceneConfig;
}

export const CesiumViewer = ({ config }: CesiumViewerProps) => {
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    let viewer: import("cesium").Viewer | null = null;
    let destroyed = false;

    async function init() {
      const Cesium = await import("cesium");

      if (destroyed || !containerRef.current) return;

      (window as unknown as { CESIUM_BASE_URL?: string }).CESIUM_BASE_URL =
        "/static/js/cesium/";

      viewer = new Cesium.Viewer(containerRef.current, {
        animation: false,
        timeline: false,
        baseLayerPicker: true,
        geocoder: false,
        homeButton: true,
        sceneModePicker: true,
        navigationHelpButton: false,
        fullscreenButton: true,
        terrain: config.settings.enable_lighting
          ? Cesium.Terrain.fromWorldTerrain()
          : undefined,
      });

      const { camera } = config;
      viewer.camera.setView({
        destination: Cesium.Cartesian3.fromDegrees(
          camera.longitude,
          camera.latitude,
          camera.height
        ),
        orientation: {
          heading: Cesium.Math.toRadians(camera.heading),
          pitch: Cesium.Math.toRadians(camera.pitch),
          roll: Cesium.Math.toRadians(camera.roll),
        },
      });

      if (config.settings.background_color) {
        viewer.scene.backgroundColor = Cesium.Color.fromCssColorString(
          config.settings.background_color
        );
      }

      viewer.scene.globe.enableLighting = config.settings.enable_lighting;
      viewer.shadows = config.settings.enable_shadows;

      for (const tileset of config.tilesets) {
        if (!tileset.url) continue;
        try {
          const ts = await Cesium.Cesium3DTileset.fromUrl(tileset.url);
          viewer.scene.primitives.add(ts);
        } catch {
          // External or local tileset may be unavailable in dev
        }
      }

      for (const model of config.models) {
        if (!model.url) continue;
        const meta = model.metadata;
        const lon = (meta.longitude as number) ?? camera.longitude;
        const lat = (meta.latitude as number) ?? camera.latitude;
        const height = (meta.height as number) ?? 0;
        const scale = (meta.scale as number) ?? 1;

        try {
          const entity = viewer.entities.add({
            name: model.display_name,
            position: Cesium.Cartesian3.fromDegrees(lon, lat, height),
            model: {
              uri: model.url,
              scale,
            },
          });
          void entity;
        } catch {
          // Model load errors are non-fatal
        }
      }
    }

    init();

    return () => {
      destroyed = true;
      viewer?.destroy();
    };
  }, [config]);

  return <div ref={containerRef} className="ngw-threed-cesium-viewer" />;
};

CesiumViewer.displayName = "CesiumViewer";
