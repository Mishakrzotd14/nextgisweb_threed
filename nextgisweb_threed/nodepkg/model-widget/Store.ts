import { action, observable } from "mobx";

import type { FileUploadObject } from "@nextgisweb/file-upload/type/api";
import type { EditorStore } from "@nextgisweb/resource/type";

export interface ThreedModelRead {
  metadata?: { format?: string };
}

export interface ThreedModelWrite {
  file_upload?: FileUploadObject;
  metadata?: { format?: string };
}

export class Store implements EditorStore<ThreedModelRead, ThreedModelWrite, ThreedModelWrite> {
  readonly identity = "threed_model";

  @observable.ref accessor file: FileUploadObject | null = null;
  @observable.ref accessor format = "glb";
  @observable.ref accessor dirty = false;

  @action
  load(value: ThreedModelRead) {
    this.format = value.metadata?.format ?? "glb";
    this.file = null;
    this.dirty = false;
  }

  dump() {
    if (!this.dirty) return undefined;
    const result: ThreedModelWrite = { metadata: { format: this.format } };
    if (this.file) result.file_upload = this.file;
    return result;
  }

  get isValid() {
    return true;
  }

  @action
  setFile(file: FileUploadObject | null) {
    this.file = file;
    this.dirty = true;
    if (file?.name) {
      const ext = file.name.split(".").pop()?.toLowerCase();
      if (ext === "gltf" || ext === "glb") this.format = ext;
    }
  }
}
