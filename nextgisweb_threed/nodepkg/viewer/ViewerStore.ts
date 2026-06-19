import { action, observable, runInAction } from "mobx";

import type { ViewerSceneConfig } from "./type";

export class ViewerStore {
  readonly id: number;

  @observable.ref accessor config: ViewerSceneConfig | null = null;
  @observable.ref accessor loading = true;
  @observable.ref accessor error: string | null = null;

  constructor(id: number) {
    this.id = id;
  }

  @action
  async load() {
    this.loading = true;
    this.error = null;
    try {
      const res = await fetch(`/api/resource/${this.id}/3d/config`, {
        credentials: "same-origin",
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = (await res.json()) as ViewerSceneConfig;
      runInAction(() => {
        this.config = data;
        this.loading = false;
      });
    } catch (e) {
      runInAction(() => {
        this.error = e instanceof Error ? e.message : String(e);
        this.loading = false;
      });
    }
  }
}
