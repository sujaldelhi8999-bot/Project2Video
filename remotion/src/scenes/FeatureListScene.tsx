import React from "react";
import { AbsoluteFill } from "remotion";
import { SceneProps, useFadeIn, useRise } from "./common";

const Row: React.FC<{ text: string; index: number; theme: SceneProps["theme"] }> = ({ text, index, theme }) => {
  const rise = useRise(10 + index * 8);
  return (
    <div
      style={{
        opacity: rise, transform: `translateX(${(1 - rise) * -60}px)`,
        display: "flex", alignItems: "center", gap: 28, fontSize: 56,
        background: theme.panel, padding: "22px 36px", borderRadius: 18,
      }}
    >
      <div style={{ width: 16, height: 16, borderRadius: 8, background: theme.accent2 }} />
      {text}
    </div>
  );
};

export const FeatureListScene: React.FC<SceneProps & { heading?: string; items?: string[] }> = ({ heading, items = [], theme }) => {
  const h = useFadeIn(0);
  return (
    <AbsoluteFill style={{ padding: "110px 160px 220px" }}>
      <div style={{ opacity: h, fontSize: 84, fontWeight: 800, marginBottom: 44 }}>{heading}</div>
      <div style={{ display: "flex", flexDirection: "column", gap: 20 }}>
        {items.map((t, i) => <Row key={i} text={t} index={i} theme={theme} />)}
      </div>
    </AbsoluteFill>
  );
};
