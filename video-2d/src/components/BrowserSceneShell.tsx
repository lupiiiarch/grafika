import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { PuppetCharacter } from "./PuppetCharacter";

export type ShellTheme = "search" | "venus" | "mars" | "saturn";

type Props = {
  readonly sceneStartFrame: number;
  readonly theme?: ShellTheme;
  readonly leoShowSweat?: boolean;
  readonly accentGlow?: string;
  readonly cameraScale?: number;
  readonly cameraY?: number;
  readonly children: React.ReactNode;
};

const THEME_CONFIG: Record<
  ShellTheme,
  { bg: string; particleColor: string; ringColor: string; glow: string }
> = {
  search: {
    bg: "radial-gradient(circle at 50% 35%, #1E293B 0%, #0F172A 65%, #020617 100%)",
    particleColor: "#38BDF8",
    ringColor: "rgba(56, 189, 248, 0.14)",
    glow: "rgba(56, 189, 248, 0.22)",
  },
  venus: {
    bg: "radial-gradient(circle at 50% 35%, #3B180E 0%, #1C0D0A 65%, #090404 100%)",
    particleColor: "#FB923C",
    ringColor: "rgba(251, 146, 60, 0.16)",
    glow: "rgba(249, 115, 22, 0.28)",
  },
  mars: {
    bg: "radial-gradient(circle at 50% 35%, #381418 0%, #1B0A0D 65%, #080305 100%)",
    particleColor: "#F87171",
    ringColor: "rgba(248, 113, 113, 0.14)",
    glow: "rgba(239, 68, 68, 0.24)",
  },
  saturn: {
    bg: "radial-gradient(circle at 50% 35%, #2D230B 0%, #161108 65%, #070603 100%)",
    particleColor: "#FACC15",
    ringColor: "rgba(250, 204, 21, 0.15)",
    glow: "rgba(234, 179, 8, 0.25)",
  },
};

const STARS = Array.from({ length: 28 }, (_, i) => ({
  x: ((i * 173 + 47) % 1860) + 30,
  y: ((i * 97 + 29) % 980) + 40,
  r: 1.4 + (i % 3) * 0.9,
  phase: i * 0.7,
  speed: 1.5 + (i % 4) * 0.5,
}));

const PARTICLES = Array.from({ length: 16 }, (_, i) => ({
  x0: ((i * 139 + 80) % 1800) + 60,
  y0: ((i * 83 + 50) % 950) + 60,
  r: 3 + (i % 4) * 1.5,
  vx: ((i % 2 === 0 ? 1 : -1) * (12 + (i % 5) * 4)),
  vy: -14 - (i % 4) * 5,
}));

export const BrowserSceneShell: React.FC<Props> = ({
  sceneStartFrame,
  theme = "search",
  leoShowSweat = false,
  accentGlow,
  cameraScale = 1,
  cameraY = 0,
  children,
}) => {
  const localFrame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const globalFrame = sceneStartFrame + localFrame;
  const t = localFrame / fps;

  const cfg = THEME_CONFIG[theme];
  const glow = accentGlow ?? cfg.glow;

  return (
    <AbsoluteFill
      style={{
        background: cfg.bg,
        overflow: "hidden",
      }}
    >
      {/* Animated twinkling stars & rotating cosmic rings */}
      <svg
        width="1920"
        height="1080"
        viewBox="0 0 1920 1080"
        style={{ position: "absolute", inset: 0, pointerEvents: "none" }}
      >
        {STARS.map((s, idx) => {
          const op = 0.25 + 0.55 * (0.5 + 0.5 * Math.sin(t * s.speed + s.phase));
          return <circle key={idx} cx={s.x} cy={s.y} r={s.r} fill="#FFFFFF" opacity={op} />;
        })}

        {/* Rotating subtle orbital arcs */}
        <g transform={`translate(960 480) rotate(${(t * 4).toFixed(2)})`}>
          <ellipse
            cx={0}
            cy={0}
            rx={780}
            ry={410}
            fill="none"
            stroke={cfg.ringColor}
            strokeWidth={2}
            strokeDasharray="16 20"
          />
        </g>
        <g transform={`translate(960 480) rotate(${(-t * 2.8).toFixed(2)})`}>
          <ellipse
            cx={0}
            cy={0}
            rx={900}
            ry={490}
            fill="none"
            stroke={cfg.ringColor}
            strokeWidth={1.5}
            strokeDasharray="10 26"
          />
        </g>

        {/* Drifting thematic embers / dust / sparkles */}
        {PARTICLES.map((p, idx) => {
          const px = ((p.x0 + t * p.vx) % 1920 + 1920) % 1920;
          const py = ((p.y0 + t * p.vy) % 1080 + 1080) % 1080;
          const op = 0.16 + 0.22 * (0.5 + 0.5 * Math.sin(t * 2.2 + idx));
          return <circle key={idx} cx={px} cy={py} r={p.r} fill={cfg.particleColor} opacity={op} />;
        })}
      </svg>

      {/* Ambient glow behind browser */}
      <div
        style={{
          position: "absolute",
          left: "50%",
          top: "48%",
          width: 1240,
          height: 700,
          translate: "-50% -50%",
          background: `radial-gradient(circle, ${glow} 0%, transparent 70%)`,
          pointerEvents: "none",
        }}
      />

      {/* Centered BrowserFrame container with optional subtle camera push */}
      <div
        style={{
          position: "absolute",
          left: 350,
          top: 108,
          zIndex: 10,
          scale: `${cameraScale.toFixed(4)}`,
          translate: `0px ${cameraY.toFixed(1)}px`,
        }}
      >
        {children}
      </div>

      {/* Leo & Mia foreground reaction hosts */}
      <div
        style={{
          position: "absolute",
          left: 18,
          bottom: 0,
          zIndex: 25,
          pointerEvents: "none",
        }}
      >
        <PuppetCharacter
          character="leo"
          globalFrame={globalFrame}
          scale={0.66}
          cropWaistUp
          showSweat={leoShowSweat}
        />
      </div>

      <div
        style={{
          position: "absolute",
          right: 18,
          bottom: 0,
          zIndex: 25,
          pointerEvents: "none",
        }}
      >
        <PuppetCharacter
          character="mia"
          globalFrame={globalFrame}
          scale={0.66}
          cropWaistUp
        />
      </div>
    </AbsoluteFill>
  );
};
