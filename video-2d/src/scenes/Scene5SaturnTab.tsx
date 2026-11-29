import React from "react";
import { Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { BrowserFrame } from "../components/BrowserFrame";
import { BrowserSceneShell } from "../components/BrowserSceneShell";
import { SCENE_FRAMES } from "../data/timeline";

export const Scene5SaturnTab: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  // Line 13 starts at 5.692s -> Falling house & person diorama
  const showNoFloor = t >= 5.7;
  const floorSp = spring({
    frame: Math.max(0, frame - Math.round(5.7 * fps)),
    fps,
    config: { damping: 14, stiffness: 170 },
  });

  // Line 14 starts at 14.094s -> Wind speedometer 0 -> 1800 km/h
  const showWind = t >= 14.1;
  const windSp = spring({
    frame: Math.max(0, frame - Math.round(14.1 * fps)),
    fps,
    config: { damping: 14, stiffness: 170 },
  });
  const windSpeed = Math.round(
    interpolate(t, [14.4, 17.5], [120, 1800], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    })
  );
  const needleAngle = interpolate(windSpeed, [0, 1800], [-110, 70]);

  const saturnBob = Math.sin(t * 2.4) * 10;
  const fallCycle = (t * 0.55) % 1;
  const altKm = -Math.round(fallCycle * 2400);

  return (
    <BrowserSceneShell sceneStartFrame={SCENE_FRAMES.scene5.from} theme="saturn">
      <BrowserFrame
        activeTab="saturn"
        url="https://spacesearch.edu/planet/saturnus"
        stampSec={19.6}
        bgColor="#FEFCE8"
      >
        <div
          style={{
            height: "100%",
            padding: "30px 44px",
            display: "flex",
            alignItems: "center",
            gap: 38,
            background: "linear-gradient(135deg, #FEFCE8 0%, #FEF9C3 55%, #FEF08A 100%)",
            position: "relative",
            overflow: "hidden",
          }}
        >
          {/* High speed wind streaks */}
          {showWind && (
            <svg
              width="1220"
              height="630"
              viewBox="0 0 1220 630"
              style={{ position: "absolute", inset: 0, pointerEvents: "none", opacity: 0.42 }}
            >
              {[0, 1, 2, 3, 4].map((i) => {
                const x = 1400 - ((t * (720 + i * 95) + i * 260) % 1650);
                const y = 90 + i * 110;
                return (
                  <line
                    key={i}
                    x1={x}
                    y1={y}
                    x2={x + 280}
                    y2={y}
                    stroke="#0284C7"
                    strokeWidth={6}
                    strokeLinecap="round"
                  />
                );
              })}
            </svg>
          )}

          {/* Left: Saturn + sparkles */}
          <div
            style={{
              width: 390,
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              gap: 12,
              position: "relative",
            }}
          >
            <Img
              src={staticFile("assets_2d/planets/planet_saturn.png")}
              style={{
                width: 380,
                height: 380,
                translate: `0px ${saturnBob.toFixed(1)}px`,
                filter: "drop-shadow(0 16px 28px rgba(161, 98, 7, 0.35))",
              }}
            />
            <div style={{ fontSize: 38, fontWeight: 900, color: "#854D0E" }}>SATURNUS</div>
            <div style={{ fontSize: 20, fontWeight: 700, color: "#A16207" }}>
              Cincin Es Indah & Raksasa Gas
            </div>
          </div>

          {/* Right: Falling House Physics Diorama + Live Wind Speedometer */}
          <div style={{ flex: 1, display: "flex", flexDirection: "column", gap: 20 }}>
            {showNoFloor && (
              <div
                style={{
                  backgroundColor: "#FFFFFF",
                  borderRadius: 22,
                  padding: "18px 24px",
                  border: "3px solid #D97706",
                  display: "flex",
                  alignItems: "center",
                  gap: 22,
                  scale: `${interpolate(floorSp, [0, 1], [0.85, 1]).toFixed(3)}`,
                }}
              >
                {/* Animated falling house & person through dashed "NO FLOOR" */}
                <svg width="150" height="145" viewBox="0 0 150 145" style={{ flexShrink: 0 }}>
                  <rect width="150" height="145" rx="16" fill="#FEF3C7" />
                  <line
                    x1="12"
                    y1="56"
                    x2="138"
                    y2="56"
                    stroke="#DC2626"
                    strokeWidth="4"
                    strokeDasharray="8 6"
                  />
                  <g
                    transform={`translate(75, ${24 + fallCycle * 96}) rotate(${(fallCycle * 45 - 12).toFixed(1)}) scale(${(1 - fallCycle * 0.45).toFixed(2)})`}
                    opacity={1 - Math.max(0, fallCycle - 0.7) * 3}
                  >
                    <polygon points="0,-16 -18,0 18,0" fill="#DC2626" />
                    <rect x="-13" y="0" width="26" height="18" fill="#F8FAFC" stroke="#1E293B" strokeWidth="2.5" />
                  </g>
                  <text
                    x="75"
                    y="134"
                    textAnchor="middle"
                    fontSize="14"
                    fontWeight="800"
                    fill="#B45309"
                  >
                    {altKm} km
                  </text>
                </svg>

                <div>
                  <div style={{ fontSize: 30, fontWeight: 900, color: "#B45309" }}>
                    TIDAK ADA LANTAI PADAT!
                  </div>
                  <div style={{ fontSize: 20, fontWeight: 600, color: "#475569", marginTop: 4 }}>
                    Tersusun dari gas hidrogen & helium — bangun rumah langsung tembus jatuh!
                  </div>
                </div>
              </div>
            )}

            {showWind && (
              <div
                style={{
                  backgroundColor: "#FFFFFF",
                  borderRadius: 22,
                  padding: "18px 24px",
                  border: "3px solid #0284C7",
                  display: "flex",
                  alignItems: "center",
                  gap: 22,
                  scale: `${interpolate(windSp, [0, 1], [0.85, 1]).toFixed(3)}`,
                }}
              >
                {/* Live Speedometer */}
                <svg width="130" height="100" viewBox="0 0 130 100" style={{ flexShrink: 0 }}>
                  <path
                    d="M 20 82 A 45 45 0 1 1 110 82"
                    fill="none"
                    stroke="#E2E8F0"
                    strokeWidth="12"
                    strokeLinecap="round"
                  />
                  <path
                    d="M 20 82 A 45 45 0 0 1 102 42"
                    fill="none"
                    stroke="#0EA5E9"
                    strokeWidth="12"
                    strokeLinecap="round"
                  />
                  <g transform={`translate(65, 76) rotate(${needleAngle.toFixed(1)})`}>
                    <line x1="0" y1="0" x2="0" y2="-36" stroke="#DC2626" strokeWidth="5" strokeLinecap="round" />
                    <circle cx="0" cy="0" r="7" fill="#0F172A" />
                  </g>
                </svg>

                <div>
                  <div style={{ fontSize: 38, fontWeight: 900, color: "#0369A1" }}>
                    Angin {windSpeed.toLocaleString("id-ID")} km/jam
                  </div>
                  <div style={{ fontSize: 20, fontWeight: 600, color: "#475569", marginTop: 4 }}>
                    Badai supersonik & tekanan ekstrem meremukkan apa pun.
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
