import { action, observable } from "mobx";

import type { FileUploadObject } from "@nextgisweb/file-upload/type/api";
import type { EditorStore } from "@nextgisweb/resource/type";

export interface ThreedTilesetRead {
  tileset_url?: string | null;
  metadata?: { format?: string };
}

export interface ThreedTilesetWrite {
  file_upload?: FileUploadObject;
  tileset_url?: string | null;
  metadata?: { format?: string };
}

export class Store
  implements EditorStore<ThreedTilesetRead, ThreedTilesetWrite, ThreedTilesetWrite>
{
  readonly identity = "threed_tileset";

  @observable.ref accessor file: FileUploadObject | null = null;
  @observable.ref accessor tilesetUrl = "";
  @observable.ref accessor format = "3dtiles";
  @observable.ref accessor dirty = false;

  @action
  load(value: ThreedTilesetRead) {
    this.tilesetUrl = value.tileset_url ?? "";
    this.format = value.metadata?.format ?? "3dtiles";
    this.file = null;
    this.dirty = false;
  }

  dump() {
    if (!this.dirty) return undefined;
    return {
      tileset_url: this.tilesetUrl || null,
      metadata: { format: this.format },
      ...(this.file ? { file_upload: this.file } : {}),
    };
  }

  get isValid() {
    return !!(this.file || this.tilesetUrl);
  }

  @action
  setFile(file: FileUploadObject | null) {
    this.file = file;
    this.dirty = true;
  }

  @action
  setUrl(url: string) {
    this.tilesetUrl = url;
    this.dirty = true;
  }
}
