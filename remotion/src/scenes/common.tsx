import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import type { Theme } from "../theme";

export interface SceneProps {
  theme: Theme;
}

/** 0 → 1 over `frames`, starting after `delay` frames. */
export const useFadeIn = (delay = 0, frames = 18) => {
  const frame = useCurrentFrame();
  return interpolate(frame - delay, [0, frames], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
};

export const useRise = (delay = 0) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return spring({ frame: frame - delay, fps, config: { damping: 200 } });
};
