import React from "react";
import { AbsoluteFill } from "remotion";
import { SceneProps, useFadeIn, useRise } from "./common";

export const TitleScene: React.FC<SceneProps & { heading?: string; subtitle?: string }> = ({ heading, subtitle, theme }) => {
  const rise = useRise(0);
  const sub = useFadeIn(14);
  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", textAlign: "center" }}>
      <div style={{ transform: `translateY(${(1 - rise) * 40}px)`, opacity: rise, fontSize: 150, fontWeight: 800, letterSpacing: -3 }}>
        {heading}
      </div>
      <div style={{ opacity: sub, marginTop: 24, fontSize: 52, color: theme.accent }}>{subtitle}</div>
    </AbsoluteFill>
  );
};
