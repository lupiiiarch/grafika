import React from "react";
import { Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { BrowserFrame } from "../components/BrowserFrame";
import { BrowserSceneShell } from "../components/BrowserSceneShell";
import { SCENE_FRAMES } from "../data/timeline";

export const Scene3VenusTab: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  // Temp gauge & comparison bars rise 2.4s -> 7.2s
  const tempVal = Math.round(
    interpolate(t, [2.4, 7.2], [15, 465], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    })
  );
  const mercuryFill = interpolate(t, [2.4, 7.2], [12, 166], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const venusBarW = interpolate(t, [2.4, 7.2], [14, 340], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const tempSp = spring({
    frame: Math.max(0, frame - Math.round(2.0 * fps)),
    fps,
    config: { damping: 14, stiffness: 170 },
  });

  // Acid rain & melting metal diorama appears at 16.3s (line 8)
  const showAcidCard = t >= 16.3;
  const acidSp = spring({
    frame: Math.max(0, frame - Math.round(16.3 * fps)),
    fps,
    config: { damping: 14, stiffness: 170 },
  });
  const meltProgress = interpolate(t, [17.4, 21.2], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const planetRot = t * 4.5;

  return (
    <BrowserSceneShell
      sceneStartFrame={SCENE_FRAMES.scene3.from}
      theme="venus"
      leoShowSweat={t >= 9.2 && t < 17.2}
    >
      <BrowserFrame
        activeTab="venus"
        url="https://spacesearch.edu/planet/venus"
        stampSec={21.6}
        bgColor="#FFF7ED"
      >
        <div
          style={{
            height: "100%",
            padding: "30px 44px",
            display: "flex",
            alignItems: "center",
            gap: 40,
            background: "linear-gradient(135deg, #FFF7ED 0%, #FFEDD5 55%, #FED7AA 100%)",
            position: "relative",
          }}
        >
          {/* Heat wave distortion aura */}
          {t >= 4.0 && (
            <svg
              width="1220"
              height="630"
              viewBox="0 0 1220 630"
              style={{ position: "absolute", inset: 0, pointerEvents: "none", opacity: 0.45 }}
            >
              {[0, 1, 2, 3].map((i) => {
                const wy = 560 - ((t * 55 + i * 140) % 560);
                const wx = 80 + i * 70 + Math.sin(t * 3 + i) * 18;
                return (
                  <path
                    key={i}
                    d={`M ${wx} ${wy} Q ${wx + 18} ${wy - 22} ${wx} ${wy - 44} T ${wx} ${wy - 88}`}
                    fill="none"
                    stroke="#F97316"
                    strokeWidth={4}
                    strokeLinecap="round"
                    opacity={0.5}
                  />
                );
              })}
            </svg>
          )}

          {/* Left: Rotating Venus with pulsing thermal halo */}
          <div
            style={{
              width: 370,
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              gap: 14,
              position: "relative",
            }}
          >
            <div
              style={{
                position: "absolute",
                top: 10,
                width: 340,
                height: 340,
                borderRadius: 170,
                background: "radial-gradient(circle, rgba(239,68,68,0.38) 0%, transparent 72%)",
                scale: `${(1 + Math.sin(t * 3.5) * 0.06).toFixed(3)}`,
              }}
            />
            <Img
              src={staticFile("assets_2d/planets/planet_venus.png")}
              style={{
                width: 330,
                height: 330,
                rotate: `${planetRot.toFixed(2)}deg`,
                filter: "drop-shadow(0 0 30px rgba(249, 115, 22, 0.55))",
              }}
            />
            <div style={{ fontSize: 38, fontWeight: 900, color: "#9A3412" }}>VENUS</div>
            <div style={{ fontSize: 20, fontWeight: 700, color: "#C2410C" }}>
              Diameter 12.104 km (~95% Bumi)
            </div>
          </div>

          {/* Right: Live Temperature Sim + Acid Rain Diorama */}
          <div style={{ flex: 1, display: "flex", flexDirection: "column", gap: 22 }}>
            {/* Live Mercury Thermometer + Bumi vs Venus comparison bar */}
            <div
              style={{
                backgroundColor: "#FFFFFF",
                borderRadius: 22,
                padding: "20px 26px",
                border: "3px solid #FB923C",
                display: "flex",
                alignItems: "center",
                gap: 24,
                boxShadow: "0 12px 26px rgba(154, 52, 18, 0.12)",
                opacity: t >= 2.0 ? 1 : 0.3,
                scale: t >= 2.0 ? `${interpolate(tempSp, [0, 1], [0.88, 1]).toFixed(3)}` : "1",
              }}
            >
              {/* Animated SVG Mercury Thermometer */}
              <svg width="86" height="170" viewBox="0 0 180 320" style={{ flexShrink: 0 }}>
                <rect x="64" y="20" width="52" height="215" rx="26" fill="#F8FAFC" stroke="#1E293B" strokeWidth="6" />
                <circle cx="90" cy="252" r="46" fill="#F8FAFC" stroke="#1E293B" strokeWidth="6" />
                <rect x="74" y="34" width="32" height="198" rx="16" fill="#FEE2E2" />
                <rect x="74" y={214 - mercuryFill} width="32" height={mercuryFill + 24} rx="14" fill="#EF4444" />
                <circle cx="90" cy="252" r="35" fill="#DC2626" />
              </svg>

              <div style={{ flex: 1 }}>
                <div style={{ fontSize: 20, fontWeight: 800, color: "#9A3412" }}>
                  SUHU PERMUKAAN EKSTREM
                </div>
                <div style={{ fontSize: 64, fontWeight: 900, color: "#DC2626", lineHeight: 1.02 }}>
                  {tempVal}°C
                </div>

                {/* Comparison bar: Bumi vs Venus */}
                <div style={{ display: "flex", flexDirection: "column", gap: 6, marginTop: 8 }}>
                  <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                    <span style={{ width: 65, fontSize: 16, fontWeight: 700, color: "#0284C7" }}>Bumi</span>
                    <div style={{ width: 14, height: 14, borderRadius: 7, backgroundColor: "#0EA5E9" }} />
                    <span style={{ fontSize: 16, fontWeight: 700, color: "#475569" }}>15°C</span>
                  </div>
                  <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                    <span style={{ width: 65, fontSize: 16, fontWeight: 800, color: "#DC2626" }}>Venus</span>
                    <div
                      style={{
                        width: venusBarW,
                        height: 16,
                        borderRadius: 8,
                        background: "linear-gradient(90deg, #F97316, #DC2626)",
                      }}
                    />
                  </div>
                </div>
              </div>
            </div>

            {/* Live Acid Rain + Melting Metal Bar Diorama */}
            {showAcidCard && (
              <div
                style={{
                  backgroundColor: "#FFFFFF",
                  borderRadius: 22,
                  padding: "18px 26px",
                  border: "3px solid #EAB308",
                  display: "flex",
                  alignItems: "center",
                  gap: 24,
                  boxShadow: "0 12px 26px rgba(133, 77, 14, 0.14)",
                  scale: `${interpolate(acidSp, [0, 1], [0.85, 1]).toFixed(3)}`,
                }}
              >
                <svg width="160" height="135" viewBox="0 0 180 150" style={{ flexShrink: 0 }}>
                  {/* Toxic cloud */}
                  <path
                    d="M36 58 H144 A22 22 0 0 0 148 16 A30 30 0 0 0 92 8 A25 25 0 0 0 36 58 Z"
                    fill="#FDE047"
                    stroke="#854D0E"
                    strokeWidth="4"
                  />
                  {/* Falling acid droplets */}
                  {[0, 1, 2, 3].map((d) => {
                    const dropP = (t * 1.4 + d * 0.25) % 1;
                    const dx = 48 + d * 28;
                    const dy = 62 + dropP * 54;
                    return (
                      <circle
                        key={d}
                        cx={dx}
                        cy={dy}
                        r={5}
                        fill="#EAB308"
                        opacity={1 - dropP * 0.6}
                      />
                    );
                  })}
                  {/* Metal bar melting into puddle */}
                  <rect
                    x={42 - meltProgress * 12}
                    y={114 + meltProgress * 14}
                    width={96 + meltProgress * 36}
                    height={24 - meltProgress * 14}
                    rx={6 + meltProgress * 6}
                    fill="#64748B"
                    stroke="#1E293B"
                    strokeWidth="3"
                  />
                </svg>

                <div>
                  <div style={{ fontSize: 30, fontWeight: 900, color: "#854D0E" }}>
                    Hujan Asam Sulfat
                  </div>
                  <div style={{ fontSize: 20, fontWeight: 600, color: "#475569", marginTop: 4 }}>
                    Awan beracun & korosif — logam pun langsung meleleh!
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      </BrowserFrame>
    </BrowserSceneShell>
  );
};
