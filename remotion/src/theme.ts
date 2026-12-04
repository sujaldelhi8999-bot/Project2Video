export interface Theme {
  bg: string;
  panel: string;
  text: string;
  muted: string;
  accent: string;
  accent2: string;
  font: string;
  mono: string;
}

export const themes: Record<"dark" | "light", Theme> = {
  dark: {
    bg: "#0b1020", panel: "#151b2e", text: "#f3f5fb", muted: "#8f9bb8",
    accent: "#5b8cff", accent2: "#38d6a8",
    font: "Inter, 'Segoe UI', Helvetica, Arial, sans-serif",
    mono: "'JetBrains Mono', 'Fira Code', Menlo, Consolas, monospace",
  },
  light: {
    bg: "#f6f7fb", panel: "#ffffff", text: "#12172b", muted: "#5d6785",
    accent: "#2f5bea", accent2: "#0f9d77",
    font: "Inter, 'Segoe UI', Helvetica, Arial, sans-serif",
    mono: "'JetBrains Mono', 'Fira Code', Menlo, Consolas, monospace",
  },
};
