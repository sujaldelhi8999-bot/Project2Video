import React from "react";
import { Composition } from "remotion";
import { Main } from "./Main";
import { Storyboard, sceneSeconds } from "./types";

const defaultStoryboard: Storyboard = {
  title: "Demo",
  video_type: "overview",
  scenes: [
    { type: "title", narration: "Meet Demo, a short example project.", props: { heading: "Demo", subtitle: "Preview in Remotion Studio" } },
    { type: "feature_list", narration: "It shows how scenes look.", props: { heading: "Features", items: ["Fast", "Simple", "Readable"] } },
    { type: "outro", narration: "Thanks for watching.", props: { heading: "Demo", subtitle: "Thanks for watching" } },
  ],
};

const FPS = 30;

export const Root: React.FC = () => (
  <Composition
    id="Main"
    component={Main}
    width={1920}
    height={1080}
    fps={FPS}
    durationInFrames={FPS * 10}
    defaultProps={{ storyboard: defaultStoryboard }}
    calculateMetadata={({ props }) => {
      const fps = props.storyboard.fps ?? FPS;
      const seconds = props.storyboard.scenes.reduce((a, s) => a + sceneSeconds(s), 0);
      return { durationInFrames: Math.max(1, Math.round(seconds * fps)), fps };
    }}
  />
);
