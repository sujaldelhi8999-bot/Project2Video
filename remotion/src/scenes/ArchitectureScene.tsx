import React from "react";
import { AbsoluteFill } from "remotion";
import { SceneProps, useFadeIn, useRise } from "./common";

interface Node { id: string; label: string }
interface Edge { from: string; to: string; label?: string }

const W = 1920, H = 1080;
const BOX_W = 340, BOX_H = 120;

/** Lay nodes out in up to two rows so labels stay readable. */
const layout = (nodes: Node[]) => {
  const perRow = nodes.length <= 4 ? nodes.length : Math.ceil(nodes.length / 2);
  const rows = Math.ceil(nodes.length / perRow);
  const pos: Record<string, { x: number; y: number }> = {};
  nodes.forEach((n, i) => {
    const r = Math.floor(i / perRow), c = i % perRow;
    const inRow = Math.min(perRow, nodes.length - r * perRow);
    pos[n.id] = {
      x: (W / (inRow + 1)) * (c + 1),
      y: rows === 1 ? 430 : 300 + r * 270,
    };
  });
  return pos;
};

export const ArchitectureScene: React.FC<SceneProps & { nodes?: Node[]; edges?: Edge[]; heading?: string }> = ({
  nodes = [], edges = [], heading = "How it fits together", theme,
}) => {
  const h = useFadeIn(0);
  const line = useFadeIn(24, 30);
  const pos = layout(nodes);
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", top: 90, left: 160, opacity: h, fontSize: 80, fontWeight: 800 }}>{heading}</div>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <marker id="arrow" markerWidth="12" markerHeight="12" refX="10" refY="6" orient="auto">
            <path d="M0,0 L12,6 L0,12 z" fill={theme.accent} />
          </marker>
        </defs>
        {edges.map((e, i) => {
          const a = pos[e.from], b = pos[e.to];
          if (!a || !b) return null;
          const dx = b.x - a.x, dy = b.y - a.y, len = Math.hypot(dx, dy) || 1;
          const pad = Math.abs(dx) > Math.abs(dy) ? BOX_W / 2 : BOX_H / 2;
          const x1 = a.x + (dx / len) * pad, y1 = a.y + (dy / len) * pad;
          const x2 = b.x - (dx / len) * (pad + 12), y2 = b.y - (dy / len) * (pad + 12);
          return (
            <g key={i} opacity={line}>
              <line x1={x1} y1={y1} x2={x2} y2={y2} stroke={theme.accent} strokeWidth={5} markerEnd="url(#arrow)" />
              {e.label ? <text x={(x1 + x2) / 2} y={(y1 + y2) / 2 - 14} fill={theme.muted} fontSize={28} textAnchor="middle">{e.label}</text> : null}
            </g>
          );
        })}
      </svg>
      {nodes.map((n, i) => <NodeBox key={n.id} node={n} p={pos[n.id]} index={i} theme={theme} />)}
    </AbsoluteFill>
  );
};

const NodeBox: React.FC<{ node: Node; p: { x: number; y: number }; index: number; theme: SceneProps["theme"] }> = ({ node, p, index, theme }) => {
  const r = useRise(6 + index * 6);
  return (
    <div
      style={{
        position: "absolute", left: p.x - BOX_W / 2, top: p.y - BOX_H / 2, width: BOX_W, height: BOX_H,
        display: "flex", alignItems: "center", justifyContent: "center", textAlign: "center",
        background: theme.panel, border: `3px solid ${theme.accent}`, borderRadius: 20, fontSize: 38, fontWeight: 600,
        padding: "0 16px", opacity: r, transform: `scale(${0.85 + 0.15 * r})`,
      }}
    >
      {node.label}
    </div>
  );
};
