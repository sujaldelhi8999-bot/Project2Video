import React from "react";
import { AbsoluteFill, Audio, Series, staticFile, useVideoConfig } from "remotion";
import { Storyboard, Scene, sceneSeconds } from "./types";
import { themes } from "./theme";
import { TitleScene } from "./scenes/TitleScene";
import { FeatureListScene } from "./scenes/FeatureListScene";
import { CodeHighlightScene } from "./scenes/CodeHighlightScene";
import { ArchitectureScene } from "./scenes/ArchitectureScene";
import { TechStackScene } from "./scenes/TechStackScene";
import { OutroScene } from "./scenes/OutroScene";

const renderScene = (scene: Scene, theme: (typeof themes)["dark"]) => {
  switch (scene.type) {
    case "title": return <TitleScene {...scene.props} theme={theme} />;
    case "feature_list": return <FeatureListScene {...scene.props} theme={theme} />;
    case "code_highlight": return <CodeHighlightScene {...scene.props} theme={theme} />;
    case "architecture": return <ArchitectureScene {...scene.props} theme={theme} />;
    case "tech_stack": return <TechStackScene {...scene.props} theme={theme} />;
    case "outro": return <OutroScene {...scene.props} theme={theme} />;
    default: return null;
  }
};

export const Main: React.FC<{ storyboard: Storyboard }> = ({ storyboard }) => {
  const { fps } = useVideoConfig();
  const theme = themes[storyboard.theme ?? "dark"];
  return (
    <AbsoluteFill style={{ background: theme.bg, fontFamily: theme.font, color: theme.text }}>
      <Series>
        {storyboard.scenes.map((scene, i) => (
          <Series.Sequence key={i} durationInFrames={Math.max(1, Math.round(sceneSeconds(scene) * fps))}>
            {renderScene(scene, theme)}
            {scene.audio ? <Audio src={staticFile(scene.audio)} /> : null}
            <Caption text={scene.narration} theme={theme} />
          </Series.Sequence>
        ))}
      </Series>
    </AbsoluteFill>
  );
};

const Caption: React.FC<{ text: string; theme: (typeof themes)["dark"] }> = ({ text, theme }) => (
  <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 56 }}>
    <div
      style={{
        maxWidth: 1500, textAlign: "center", fontSize: 38, lineHeight: 1.35,
        background: theme.panel + "e6", padding: "14px 28px", borderRadius: 14, color: theme.text,
      }}
    >
      {text}
    </div>
  </AbsoluteFill>
);
