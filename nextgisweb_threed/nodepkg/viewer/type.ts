export interface ViewerSceneConfig {
  id: number;
  display_name: string;
  terrain_id?: number | null;
  terrain?: {
    id: number;
    display_name: string;
    url?: string;
    config: Record<string, unknown>;
  } | null;
  tilesets: Array<{
    id: number;
    display_name: string;
    url?: string;
    metadata: Record<string, unknown>;
  }>;
  models: Array<{
    id: number;
    display_name: string;
    url?: string;
    metadata: Record<string, unknown>;
  }>;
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
