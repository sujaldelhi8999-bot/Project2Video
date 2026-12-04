export type SceneType =
  | "title"
  | "feature_list"
  | "code_highlight"
  | "architecture"
  | "tech_stack"
  | "outro";

export interface Scene {
  type: SceneType;
  narration: string;
  duration_sec?: number;
  audio?: string; // path relative to public/, e.g. "audio/scene_00.mp3"
  props: Record<string, any>;
}

export interface Storyboard {
  title: string;
  video_type: "overview" | "walkthrough" | "portfolio";
  fps?: number;
  theme?: "dark" | "light";
  scenes: Scene[];
}

export const sceneSeconds = (s: Scene): number => {
  if (s.duration_sec) return s.duration_sec;
  const words = s.narration.split(/\s+/).filter(Boolean).length;
  return Math.max(3, words / 2.5 + 0.6);
};
