import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { PuppetCharacter } from "../components/PuppetCharacter";
import { SCENE_FRAMES } from "../data/timeline";

const EXHAUST_PIPES = [
  { x: 265, y: 745, phase: 0.0 },
  { x: 1010, y: 755, phase: 0.35 },
  { x: 1125, y: 765, phase: 0.7 },
];

const FLIES = [
  { cx: 1715, cy: 740, rx: 32, ry: 18, speed: 3.1, phase: 0.0 },
  { cx: 1775, cy: 760, rx: 26, ry: 22, speed: 3.9, phase: 2.1 },
  { cx: 1825, cy: 790, rx: 36, ry: 16, speed: 2.7, phase: 4.0 },
];

const SOOT_DUST = Array.from({ length: 18 }, (_, i) => ({
  x0: (i * 117 + 40) % 1920,
  y0: (i * 67 + 120) % 820,
  r: 2.2 + (i % 3) * 1.1,
  vx: 18 + (i % 4) * 6,
  vy: -6 - (i % 3) * 4,
}));

export const Scene1CityPollution: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const globalFrame = SCENE_FRAMES.scene1.from + frame;
  const durSec = SCENE_FRAMES.scene1.duration / fps;

  // Gentle camera drift + smooth push-in toward Mia's browser idea at end
  const bgScale = interpolate(t, [0, durSec - 0.6, durSec], [1.04, 1.0, 1.14], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const bgX = interpolate(t, [0, durSec], [-14, 14], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Parallax smog clouds
  const smog1 = ((t * 14) % 420) - 210;
  const smog2 = -((t * 9) % 360) + 180;

  // Thought bubble during Leo's 2nd line (9.272s - 15.806s)
  const bubbleStartF = Math.round(9.27 * fps);
  const bubbleIn = spring({
    frame: Math.max(0, frame - bubbleStartF),
    fps,
    config: { damping: 14, stiffness: 170 },
  });
  const bubbleOpacity =
    t >= 9.27 && t <= 16.0
      ? interpolate(t, [9.27, 9.55, 15.6, 16.0], [0, 1, 1, 0], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        })
      : 0;

  const showSweat = t < 9.27;
  const charEnter = spring({ frame, fps, config: { damping: 18, stiffness: 140 } });
  const charY = interpolate(charEnter, [0, 1], [60, 0]);

  return (
    <AbsoluteFill style={{ overflow: "hidden", backgroundColor: "#334155" }}>
      {/* Polluted city background */}
      <Img
        src={staticFile("assets_2d/backgrounds/bg_city_polluted.png")}
        style={{
          width: 1920,
          height: 1080,
          objectFit: "cover",
          scale: `${bgScale.toFixed(4)}`,
          translate: `${bgX.toFixed(1)}px 0px`,
        }}
      />

      {/* Living pollution atmosphere: rising car exhaust puffs, drifting smog, stink lines, buzzing flies */}
      <svg
        width="1920"
        height="1080"
        viewBox="0 0 1920 1080"
        style={{ position: "absolute", inset: 0, pointerEvents: "none", zIndex: 5 }}
      >
        {/* Drifting smog haze bands */}
        <ellipse cx={450 + smog1} cy={140} rx={420} ry={75} fill="#78716C" opacity={0.18} />
        <ellipse cx={1400 + smog2} cy={190} rx={460} ry={85} fill="#A8A29E" opacity={0.16} />

        {/* Animated car exhaust smoke puffs */}
        {EXHAUST_PIPES.map((pipe, pIdx) =>
          [0, 1, 2, 3].map((k) => {
            const cyc = (t * 0.55 + pipe.phase + k * 0.25) % 1;
            const px = pipe.x - cyc * 65 + Math.sin(cyc * 6 + pIdx) * 8;
            const py = pipe.y - cyc * 95;
            const rad = 12 + cyc * 24;
            const op = (1 - cyc) * 0.52;
            return (
              <circle
                key={`${pIdx}-${k}`}
                cx={px}
                cy={py}
                r={rad}
                fill="#1F2937"
                opacity={op}
              />
            );
          })
        )}

        {/* Wavy stink lines above garbage bags on right sidewalk */}
        {[0, 1, 2].map((i) => {
          const baseX = 1695 + i * 52;
          const waveY = ((t * 28 + i * 18) % 45);
          const op = Math.sin(((waveY / 45) * Math.PI)) * 0.55;
          return (
            <path
              key={i}
              d={`M ${baseX} ${770 - waveY} Q ${baseX - 10} ${748 - waveY} ${baseX + 4} ${728 - waveY} T ${baseX} ${696 - waveY}`}
              fill="none"
              stroke="#65A30D"
              strokeWidth={3.5}
              strokeLinecap="round"
              opacity={op}
            />
          );
        })}

        {/* Buzzing flies around garbage */}
        {FLIES.map((f, idx) => {
          const fx = f.cx + Math.cos(t * f.speed + f.phase) * f.rx;
          const fy = f.cy + Math.sin(t * f.speed * 1.4 + f.phase) * f.ry;
          return (
            <g key={idx} transform={`translate(${fx.toFixed(1)}, ${fy.toFixed(1)})`}>
              <circle cx={0} cy={0} r={3.5} fill="#0F172A" />
              <ellipse cx={-3} cy={-3} rx={3} ry={1.6} fill="#E2E8F0" opacity={0.75} />
            </g>
          );
        })}

        {/* Floating soot/dust specks */}
        {SOOT_DUST.map((d, idx) => {
          const dx = (d.x0 + t * d.vx) % 1920;
          const dy = ((d.y0 + t * d.vy) % 850 + 850) % 850;
          return <circle key={idx} cx={dx} cy={dy} r={d.r} fill="#44403C" opacity={0.28} />;
        })}
      </svg>

      {/* Thought bubble above Leo */}
      {bubbleOpacity > 0 && (
        <div
          style={{
            position: "absolute",
            left: 495,
            top: 118,
            width: 340,
            height: 235,
            opacity: bubbleOpacity,
            scale: `${interpolate(bubbleIn, [0, 1], [0.5, 1]).toFixed(3)}`,
            zIndex: 20,
            pointerEvents: "none",
          }}
        >
          <Img
            src={staticFile("assets_2d/svg/thought_bubble.svg")}
            style={{ width: "100%", height: "100%" }}
          />
          <div
            style={{
              position: "absolute",
              left: 70,
              top: 34,
              display: "flex",
              alignItems: "center",
              gap: 14,
            }}
          >
            <Img
              src={staticFile("assets_2d/planets/planet_earth.png")}
              style={{
                width: 92,
                height: 92,
                rotate: `${(t * 14).toFixed(1)}deg`,
              }}
            />
            <span
              style={{
                fontSize: 62,
                fontWeight: 900,
                color: "#0284C7",
                fontFamily: "system-ui, sans-serif",
                scale: `${(1 + Math.sin(t * 4) * 0.08).toFixed(3)}`,
              }}
            >
              ➜ ?
            </span>
          </div>
        </div>
      )}

      {/* Leo (left sidewalk) */}
      <div
        style={{
          position: "absolute",
          left: 330,
          bottom: 122,
          translate: `0px ${charY.toFixed(1)}px`,
          zIndex: 15,
        }}
      >
        <PuppetCharacter
          character="leo"
          globalFrame={globalFrame}
          scale={0.68}
          showSweat={showSweat}
        />
      </div>

      {/* Mia (right sidewalk) */}
      <div
        style={{
          position: "absolute",
          right: 330,
          bottom: 122,
          translate: `0px ${charY.toFixed(1)}px`,
          zIndex: 15,
        }}
      >
        <PuppetCharacter character="mia" globalFrame={globalFrame} scale={0.68} />
      </div>

      {/* Smooth fade bridge on last 0.35s */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          backgroundColor: "#0F172A",
          opacity: interpolate(t, [durSec - 0.35, durSec], [0, 0.85], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
            easing: Easing.in(Easing.ease),
          }),
          pointerEvents: "none",
          zIndex: 30,
        }}
      />
    </AbsoluteFill>
  );
};
