import React from "react";
import { AbsoluteFill } from "remotion";
import { SceneProps, useFadeIn, useRise } from "./common";

const Chip: React.FC<{ text: string; index: number; theme: SceneProps["theme"] }> = ({ text, index, theme }) => {
  const r = useRise(8 + index * 5);
  return (
    <div style={{ opacity: r, transform: `scale(${0.8 + 0.2 * r})`, fontSize: 52, fontWeight: 600, padding: "20px 40px", borderRadius: 999, background: theme.panel, border: `3px solid ${theme.accent2}` }}>
      {text}
    </div>
  );
};

export const TechStackScene: React.FC<SceneProps & { heading?: string; items?: string[] }> = ({ heading = "Tech stack", items = [], theme }) => {
  const h = useFadeIn(0);
  return (
    <AbsoluteFill style={{ padding: "110px 160px 220px" }}>
      <div style={{ opacity: h, fontSize: 84, fontWeight: 800, marginBottom: 60 }}>{heading}</div>
      <div style={{ display: "flex", flexWrap: "wrap", gap: 28 }}>
        {items.map((t, i) => <Chip key={i} text={t} index={i} theme={theme} />)}
      </div>
    </AbsoluteFill>
  );
};
