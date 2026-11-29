import React from "react";
import { Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { BrowserFrame } from "../components/BrowserFrame";
import { BrowserSceneShell } from "../components/BrowserSceneShell";
import { SCENE_FRAMES } from "../data/timeline";

export const Scene4MarsTab: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  // O2 drains 21% -> 0.1% between 7.8s and 10.6s
  const showO2 = t >= 7.7;
  const o2Sp = spring({
    frame: Math.max(0, frame - Math.round(7.7 * fps)),
    fps,
    config: { damping: 14, stiffness: 170 },
  });
  const o2Pct = interpolate(t, [8.0, 10.5], [21.0, 0.1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const o2BarW = interpolate(o2Pct, [0.1, 21.0], [10, 320]);

  // Temp drops +15 -> -63°C + ice frost creeps in
  const showCold = t >= 11.0;
  const coldSp = spring({
    frame: Math.max(0, frame - Math.round(11.0 * fps)),
    fps,
    config: { damping: 14, stiffness: 170 },
  });
  const tempC = Math.round(
    interpolate(t, [11.2, 13.8], [15, -63], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    })
  );
  const frostOpacity = interpolate(t, [12.5, 14.5], [0, 0.55], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Dust storm + evaporating water drop during line 11 (14.86s+)
  const showDust = t >= 15.0;
  const showNoWater = t >= 18.2;
  const waterSp = spring({
    frame: Math.max(0, frame - Math.round(18.2 * fps)),
    fps,
    config: { damping: 14, stiffness: 170 },
  });
  const evapCycle = (t * 0.7) % 1;

  const planetRot = t * 4.0;

  return (
    <BrowserSceneShell sceneStartFrame={SCENE_FRAMES.scene4.from} theme="mars">
      <BrowserFrame
        activeTab="mars"
        url="https://spacesearch.edu/planet/mars"
        stampSec={22.2}
        bgColor="#FEF2F2"
      >
        <div
          style={{
            height: "100%",
            padding: "30px 44px",
            display: "flex",
            alignItems: "center",
            gap: 40,
            background: "linear-gradient(135deg, #FEF2F2 0%, #FEE2E2 55%, #FECACA 100%)",
            position: "relative",
            overflow: "hidden",
          }}
        >
          {/* Ice frost corners */}
          {frostOpacity > 0 && (
            <div
              style={{
                position: "absolute",
                inset: 0,
                boxShadow: "inset 0 0 90px rgba(56, 189, 248, 0.75)",
                opacity: frostOpacity,
                pointerEvents: "none",
              }}
            />
          )}

          {/* Mars dust storm streaks & sand grains */}
          {showDust && (
            <svg
              width="1220"
              height="630"
              viewBox="0 0 1220 630"
              style={{ position: "absolute", inset: 0, pointerEvents: "none", opacity: 0.45 }}
            >
              {[0, 1, 2, 3, 4, 5].map((i) => {
                const x = ((t * (480 + i * 70) + i * 210) % 1500) - 250;
                const y = 70 + i * 90;
                return (
                  <line
                    key={i}
                    x1={x}
                    y1={y}
                    x2={x + 220}
                    y2={y - 12}
                    stroke="#EA580C"
                    strokeWidth={6}
                    strokeLinecap="round"
                  />
                );
              })}
            </svg>
          )}

          {/* Left: Mars */}
          <div style={{ width: 370, display: "flex", flexDirection: "column", alignItems: "center", gap: 14 }}>
            <Img
              src={staticFile("assets_2d/planets/planet_mars.png")}
              style={{
                width: 330,
                height: 330,
                rotate: `${planetRot.toFixed(2)}deg`,
                filter: "drop-shadow(0 0 28px rgba(220, 38, 38, 0.4))",
              }}
            />
            <div style={{ fontSize: 38, fontWeight: 900, color: "#991B1B" }}>MARS</div>
            <div style={{ fontSize: 20, fontWeight: 700, color: "#B91C1C" }}>
              Permukaan Padat & Berbatu
            </div>
          </div>

          {/* Right: Interactive O2 drain, freeze meter, evaporating water */}
          <div style={{ flex: 1, display: "flex", flexDirection: "column", gap: 16 }}>
            {showO2 && (
              <div
                style={{
                  backgroundColor: "#FFFFFF",
                  borderRadius: 20,
                  padding: "16px 24px",
                  border: "3px solid #38BDF8",
                  display: "flex",
                  alignItems: "center",
                  gap: 20,
                  scale: `${interpolate(o2Sp, [0, 1], [0.85, 1]).toFixed(3)}`,
                }}
              >
                <Img src={staticFile("assets_2d/svg/icon_no_oxygen.svg")} style={{ width: 84, height: 84 }} />
                <div style={{ flex: 1 }}>
                  <div style={{ fontSize: 28, fontWeight: 900, color: o2Pct < 2 ? "#DC2626" : "#0369A1" }}>
                    Oksigen: {o2Pct.toFixed(1)}%
                  </div>
                  <div
                    style={{
                      width: 330,
                      height: 14,
                      backgroundColor: "#E2E8F0",
                      borderRadius: 7,
                      marginTop: 6,
                      overflow: "hidden",
                    }}
                  >
                    <div
                      style={{
                        width: o2BarW,
                        height: "100%",
                        backgroundColor: o2Pct < 2 ? "#EF4444" : "#22C55E",
                        borderRadius: 7,
                      }}
                    />
                  </div>
                  <div style={{ fontSize: 18, fontWeight: 600, color: "#475569", marginTop: 4 }}>
                    Atmosfer 95% CO₂ — mustahil bernapas tanpa helm.
                  </div>
                </div>
              </div>
            )}

            {showCold && (
              <div
                style={{
                  backgroundColor: "#FFFFFF",
                  borderRadius: 20,
                  padding: "16px 24px",
                  border: "3px solid #0EA5E9",
                  display: "flex",
                  alignItems: "center",
                  gap: 20,
                  scale: `${interpolate(coldSp, [0, 1], [0.85, 1]).toFixed(3)}`,
                }}
              >
                <Img src={staticFile("assets_2d/svg/thermometer_cold.svg")} style={{ width: 64, height: 105 }} />
                <div>
                  <div style={{ fontSize: 40, fontWeight: 900, color: "#0284C7" }}>
                    Rata-rata {tempC}°C
                  </div>
                  <div style={{ fontSize: 19, fontWeight: 600, color: "#475569" }}>
                    Suhu beku ekstrem & badai debu merah raksasa.
                  </div>
                </div>
              </div>
            )}

            {showNoWater && (
              <div
                style={{
                  backgroundColor: "#FFF1F2",
                  borderRadius: 18,
                  padding: "14px 22px",
                  border: "3px solid #EF4444",
                  display: "flex",
                  alignItems: "center",
                  gap: 16,
                  scale: `${interpolate(waterSp, [0, 1], [0.85, 1]).toFixed(3)}`,
                }}
              >
                <svg width="54" height="54" viewBox="0 0 60 60">
                  <path
                    d="M30 8 C30 8 14 28 14 38 A16 16 0 0 0 46 38 C46 28 30 8 30 8 Z"
                    fill="#38BDF8"
                    opacity={1 - evapCycle}
                    transform={`translate(0, ${(-evapCycle * 10).toFixed(1)})`}
                  />
                  <line x1="10" y1="50" x2="50" y2="10" stroke="#EF4444" strokeWidth="6" strokeLinecap="round" />
                </svg>
                <div style={{ fontSize: 24, fontWeight: 800, color: "#B91C1C" }}>
                  Air Cair 0% — Langsung Membeku / Menguap!
                </div>
              </div>
            )}
          </div>
        </div>
      </BrowserFrame>
    </BrowserSceneShell>
  );
};
