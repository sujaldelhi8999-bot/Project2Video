import React from "react";
import { AbsoluteFill } from "remotion";
import { SceneProps, useFadeIn, useRise } from "./common";

export const OutroScene: React.FC<SceneProps & { heading?: string; subtitle?: string }> = ({ heading, subtitle, theme }) => {
  const r = useRise(0);
  const s = useFadeIn(16);
  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", textAlign: "center" }}>
      <div style={{ opacity: r, transform: `scale(${0.92 + 0.08 * r})`, fontSize: 130, fontWeight: 800 }}>{heading}</div>
      <div style={{ opacity: s, marginTop: 24, fontSize: 48, color: theme.accent2 }}>{subtitle}</div>
    </AbsoluteFill>
  );
};
