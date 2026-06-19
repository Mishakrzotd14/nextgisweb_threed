import { action, observable } from "mobx";

import type { FileUploadObject } from "@nextgisweb/file-upload/type/api";
import type { EditorStore } from "@nextgisweb/resource/type";

export interface ThreedTerrainRead {
  config?: { vertical_exaggeration?: number };
}

export interface ThreedTerrainWrite {
  file_upload?: FileUploadObject;
  config?: { vertical_exaggeration?: number };
}

export class Store
  implements EditorStore<ThreedTerrainRead, ThreedTerrainWrite, ThreedTerrainWrite>
{
  readonly identity = "threed_terrain";

  @observable.ref accessor file: FileUploadObject | null = null;
  @observable.ref accessor verticalExaggeration = 1;
  @observable.ref accessor dirty = false;

  @action
  load(value: ThreedTerrainRead) {
    this.verticalExaggeration = value.config?.vertical_exaggeration ?? 1;
    this.file = null;
    this.dirty = false;
  }

  dump() {
    if (!this.dirty) return undefined;
    return {
      config: { vertical_exaggeration: this.verticalExaggeration },
      ...(this.file ? { file_upload: this.file } : {}),
    };
  }

  get isValid() {
    return true;
  }

  @action
  setFile(file: FileUploadObject | null) {
    this.file = file;
    this.dirty = true;
  }
}
