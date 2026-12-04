import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { SceneProps, useFadeIn } from "./common";

const MAX_LINES = 18;

export const CodeHighlightScene: React.FC<
  SceneProps & { file?: string; language?: string; code?: string; highlight_lines?: [number, number]; caption?: string }
> = ({ file, language, code = "", highlight_lines = [1, 1], caption, theme }) => {
  const frame = useCurrentFrame();
  const appear = useFadeIn(0);
  const lines = code.split("\n");
  // Show a window of lines around the highlight so it always fits on screen.
  const start = Math.max(0, Math.min(highlight_lines[0] - 2, Math.max(0, lines.length - MAX_LINES)));
  const visible = lines.slice(start, start + MAX_LINES);
  const glow = interpolate(frame, [12, 30], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ padding: "80px 140px 220px", opacity: appear }}>
      <div style={{ display: "flex", justifyContent: "space-between", fontSize: 40, marginBottom: 24 }}>
        <span style={{ fontFamily: theme.mono, color: theme.accent }}>{file}</span>
        <span style={{ color: theme.muted }}>{language}</span>
      </div>
      <div style={{ background: theme.panel, borderRadius: 20, padding: "28px 0", fontFamily: theme.mono, fontSize: 30, lineHeight: 1.55, overflow: "hidden" }}>
        {visible.map((line, i) => {
          const n = start + i + 1;
          const hot = n >= highlight_lines[0] && n <= highlight_lines[1];
          return (
            <div key={n} style={{ display: "flex", padding: "0 32px", background: hot ? `rgba(91,140,255,${0.22 * glow})` : "transparent", opacity: hot ? 1 : 1 - 0.45 * glow }}>
              <span style={{ width: 70, color: theme.muted, textAlign: "right", paddingRight: 28, flexShrink: 0 }}>{n}</span>
              <span style={{ whiteSpace: "pre", overflow: "hidden", textOverflow: "ellipsis", maxWidth: 1450 }}>{line}</span>
            </div>
          );
        })}
      </div>
      {caption ? <div style={{ marginTop: 20, fontSize: 34, color: theme.muted }}>{caption}</div> : null}
    </AbsoluteFill>
  );
};
