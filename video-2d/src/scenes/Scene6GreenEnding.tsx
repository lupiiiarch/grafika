import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { PuppetCharacter } from "../components/PuppetCharacter";
import { SCENE_FRAMES } from "../data/timeline";

const EARTH_PILLS = [
  { label: "Suhu Pas", color: "#0284C7", sec: 3.1 },
  { label: "Oksigen 21%", color: "#16A34A", sec: 5.4 },
  { label: "Air Cair", color: "#0EA5E9", sec: 7.0 },
  { label: "Tanah Kokoh", color: "#D97706", sec: 8.5 },
];

const BIRDS = [
  { x0: 150, y0: 150, speed: 70, phase: 0.0 },
  { x0: 230, y0: 190, speed: 62, phase: 1.2 },
  { x0: 100, y0: 210, speed: 66, phase: 2.3 },
];

const LEAVES = Array.from({ length: 10 }, (_, i) => ({
  x0: (i * 190 + 120) % 1800,
  y0: (i * 95 + 60) % 700,
  vx: 24 + (i % 3) * 10,
  vy: 14 + (i % 4) * 5,
}));

export const Scene6GreenEnding: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const globalFrame = SCENE_FRAMES.scene6.from + frame;

  // Browser closes cleanly in first 0.55s
  const closingOpacity = interpolate(t, [0, 0.55], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const closingScale = interpolate(t, [0, 0.55], [1, 0.28], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.in(Easing.ease),
  });

  // Sunlight diagonal wipe revealing clean city (11.6s -> 14.4s)
  const wipePct = interpolate(t, [11.6, 14.4], [0, 130], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.ease),
  });
  const cleanBlend = interpolate(t, [11.6, 14.4], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Floating Earth + 4 Goldilocks pills (0.6s -> 14.3s)
  const earthOpacity = interpolate(t, [0.55, 1.05, 13.8, 14.4], [0, 1, 1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const earthSp = spring({
    frame: Math.max(0, frame - Math.round(0.55 * fps)),
    fps,
    config: { damping: 14, stiffness: 150 },
  });
  const earthY = Math.sin(t * 2.4) * 8;

  // Final eco banner (16.6s+)
  const showBanner = t >= 16.6;
  const bannerSp = spring({
    frame: Math.max(0, frame - Math.round(16.6 * fps)),
    fps,
    config: { damping: 13, stiffness: 165 },
  });

  return (
    <AbsoluteFill style={{ overflow: "hidden", backgroundColor: "#0F172A" }}>
      {/* Polluted city base */}
      <Img
        src={staticFile("assets_2d/backgrounds/bg_city_polluted.png")}
        style={{ position: "absolute", inset: 0, width: 1920, height: 1080, objectFit: "cover" }}
      />

      {/* Clean city revealed via diagonal sunlight wipe */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          clipPath: `polygon(0 0, ${wipePct}% 0, ${Math.max(0, wipePct - 25)}% 100%, 0 100%)`,
        }}
      >
        <Img
          src={staticFile("assets_2d/backgrounds/bg_city_clean.png")}
          style={{ width: 1920, height: 1080, objectFit: "cover" }}
        />
      </div>

      {/* Living clean-city atmosphere: sunbeams, flying birds, floating leaves */}
      {cleanBlend > 0.2 && (
        <svg
          width="1920"
          height="1080"
          viewBox="0 0 1920 1080"
          style={{
            position: "absolute",
            inset: 0,
            pointerEvents: "none",
            opacity: cleanBlend,
            zIndex: 8,
          }}
        >
          {/* Warm diagonal sunlight rays from upper-left */}
          <polygon points="0,0 520,0 1120,1080 340,1080" fill="#FEF08A" opacity={0.1} />
          <polygon points="220,0 700,0 1440,1080 860,1080" fill="#FEF9C3" opacity={0.08} />

          {/* Gentle flying birds */}
          {BIRDS.map((b, idx) => {
            const bx = (b.x0 + t * b.speed) % 2050;
            const by = b.y0 + Math.sin(t * 2.2 + b.phase) * 14;
            const flap = Math.sin(t * 10 + b.phase) * 5;
            return (
              <path
                key={idx}
                d={`M ${bx - 14} ${by + flap} Q ${bx - 6} ${by - 8} ${bx} ${by} Q ${bx + 6} ${by - 8} ${bx + 14} ${by + flap}`}
                fill="none"
                stroke="#1E293B"
                strokeWidth={3}
                strokeLinecap="round"
              />
            );
          })}

          {/* Gentle floating green leaves */}
          {LEAVES.map((lf, idx) => {
            const lx = (lf.x0 + t * lf.vx) % 1920;
            const ly = (lf.y0 + t * lf.vy) % 820;
            return (
              <ellipse
                key={idx}
                cx={lx}
                cy={ly}
                rx={6}
                ry={3.2}
                fill="#4ADE80"
                opacity={0.55}
                transform={`rotate(${((t * 45 + idx * 35) % 360).toFixed(1)} ${lx} ${ly})`}
              />
            );
          })}
        </svg>
      )}

      {/* Floating Earth + orbital glow + 4 Goldilocks badges */}
      {earthOpacity > 0 && (
        <div
          style={{
            position: "absolute",
            left: "50%",
            top: 118,
            translate: `-50% ${earthY.toFixed(1)}px`,
            opacity: earthOpacity,
            scale: `${interpolate(earthSp, [0, 1], [0.6, 1]).toFixed(3)}`,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 18,
            zIndex: 20,
            pointerEvents: "none",
          }}
        >
          <div style={{ position: "relative" }}>
            <Img
              src={staticFile("assets_2d/planets/planet_earth.png")}
              style={{
                width: 280,
                height: 280,
                rotate: `${(t * 6).toFixed(2)}deg`,
                filter: "drop-shadow(0 0 36px rgba(56, 189, 248, 0.65))",
              }}
            />
          </div>
          <div style={{ display: "flex", gap: 14 }}>
            {EARTH_PILLS.map((p) => {
              const dtF = Math.max(0, frame - Math.round(p.sec * fps));
              const sp = spring({ frame: dtF, fps, config: { damping: 14, stiffness: 180 } });
              const op = interpolate(dtF / fps, [0, 0.2], [0, 1], { extrapolateRight: "clamp" });
              return (
                <div
                  key={p.label}
                  style={{
                    backgroundColor: "rgba(255, 255, 255, 0.94)",
                    border: `3px solid ${p.color}`,
                    color: p.color,
                    fontSize: 22,
                    fontWeight: 900,
                    padding: "8px 18px",
                    borderRadius: 999,
                    opacity: op,
                    scale: `${interpolate(sp, [0, 1], [0.7, 1]).toFixed(3)}`,
                    boxShadow: "0 8px 20px rgba(15, 23, 42, 0.25)",
                    fontFamily: "system-ui, sans-serif",
                  }}
                >
                  ✓ {p.label}
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Final Eco Message Banner */}
      {showBanner && (
        <div
          style={{
            position: "absolute",
            left: "50%",
            top: 145,
            translate: "-50% 0px",
            scale: `${interpolate(bannerSp, [0, 1], [0.7, 1]).toFixed(3)}`,
            zIndex: 25,
            backgroundColor: "rgba(255, 255, 255, 0.95)",
            border: "5px solid #16A34A",
            borderRadius: 28,
            padding: "22px 46px",
            boxShadow: "0 20px 50px rgba(22, 163, 74, 0.35)",
            textAlign: "center",
            fontFamily: "system-ui, sans-serif",
          }}
        >
          <div style={{ fontSize: 52, fontWeight: 900, color: "#15803D" }}>
            JAGA BUMI KITA!
          </div>
          <div style={{ fontSize: 24, fontWeight: 700, color: "#334155", marginTop: 4 }}>
            Rumah terbaik kita cuma satu — ayo kurangi polusi bersama.
          </div>
        </div>
      )}

      {/* Leo & Mia back in the city */}
      <div style={{ position: "absolute", left: 330, bottom: 122, zIndex: 15 }}>
        <PuppetCharacter character="leo" globalFrame={globalFrame} scale={0.68} />
      </div>
      <div style={{ position: "absolute", right: 330, bottom: 122, zIndex: 15 }}>
        <PuppetCharacter character="mia" globalFrame={globalFrame} scale={0.68} />
      </div>

      {/* Closing browser transition overlay */}
      {closingOpacity > 0 && (
        <div
          style={{
            position: "absolute",
            left: 350,
            top: 108,
            width: 1220,
            height: 740,
            borderRadius: 24,
            backgroundColor: "#0F172A",
            opacity: closingOpacity,
            scale: `${closingScale.toFixed(3)}`,
            pointerEvents: "none",
            zIndex: 12,
          }}
        />
      )}
    </AbsoluteFill>
  );
};
