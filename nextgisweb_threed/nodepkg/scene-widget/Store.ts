import { action, observable } from "mobx";

import type { EditorStore } from "@nextgisweb/resource/type";

export interface SceneConfig {
  terrain_id?: number | null;
  tilesets: number[];
  models: number[];
  camera: {
    longitude: number;
    latitude: number;
    height: number;
    heading: number;
    pitch: number;
    roll: number;
  };
  settings: {
    terrain_exaggeration: number;
    enable_lighting: boolean;
    enable_shadows: boolean;
    background_color?: string | null;
    extra: Record<string, unknown>;
  };
}

export interface ThreedSceneRead {
  scene_config?: SceneConfig;
}

export interface ThreedSceneWrite {
  scene_config?: SceneConfig;
}

const defaultConfig = (): SceneConfig => ({
  terrain_id: null,
  tilesets: [],
  models: [],
  camera: {
    longitude: 0,
    latitude: 0,
    height: 1000,
    heading: 0,
    pitch: -45,
    roll: 0,
  },
  settings: {
    terrain_exaggeration: 1,
    enable_lighting: true,
    enable_shadows: false,
    background_color: null,
    extra: {},
  },
});

export class Store implements EditorStore<ThreedSceneRead, ThreedSceneWrite, ThreedSceneWrite> {
  readonly identity = "threed_scene";

  @observable.ref accessor config: SceneConfig = defaultConfig();
  @observable.ref accessor dirty = false;

  @action
  load(value: ThreedSceneRead) {
    this.config = value.scene_config ?? defaultConfig();
    this.dirty = false;
  }

  dump() {
    if (!this.dirty) return undefined;
    return { scene_config: this.config };
  }

  get isValid() {
    return true;
  }

  @action
  setConfig(config: SceneConfig) {
    this.config = config;
    this.dirty = true;
  }

  @action
  setTerrainId(id: number | null) {
    this.config = { ...this.config, terrain_id: id };
    this.dirty = true;
  }

  @action
  setIds(field: "tilesets" | "models", ids: number[]) {
    this.config = { ...this.config, [field]: ids };
    this.dirty = true;
  }
}
