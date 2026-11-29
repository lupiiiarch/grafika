import React from "react";
import { Easing, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { BrowserFrame } from "../components/BrowserFrame";
import { BrowserSceneShell } from "../components/BrowserSceneShell";
import { SCENE_FRAMES } from "../data/timeline";

const QUERY = "planet pengganti bumi yang bisa dihuni";

const CANDIDATES = [
  {
    name: "1. Venus",
    tag: "Kembaran Bumi?",
    img: "assets_2d/planets/planet_venus.png",
    color: "#F97316",
    desc: "Ukuran & massa mirip Bumi, jaraknya dekat.",
    appearSec: 4.6,
  },
  {
    name: "2. Mars",
    tag: "Planet Merah",
    img: "assets_2d/planets/planet_mars.png",
    color: "#EF4444",
    desc: "Paling populer disebut calon rumah ke-2.",
    appearSec: 5.15,
  },
  {
    name: "3. Saturnus",
    tag: "Cincin Estetik",
    img: "assets_2d/planets/planet_saturn.png",
    color: "#EAB308",
    desc: "Punya cincin raksasa yang spektakuler.",
    appearSec: 5.7,
  },
];

export const Scene2BrowserSearch: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const durSec = SCENE_FRAMES.scene2.duration / fps;

  // Typing animation 0.35s -> 3.95s
  const typedCount = Math.floor(
    interpolate(t, [0.35, 3.95], [0, QUERY.length], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    })
  );
  const typedText = QUERY.slice(0, typedCount);
  const showCaret = t < 4.3 && Math.floor(t * 3) % 2 === 0;
  const isSearching = t >= 3.95 && t < 4.55;

  // Smooth curved cursor travel toward Venus card (8.5s -> 11.0s)
  const cursorP = interpolate(t, [8.5, 11.0], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.25, 0.8, 0.25, 1),
  });
  const cursorX = interpolate(cursorP, [0, 1], [820, 225]);
  const cursorY = interpolate(cursorP, [0, 1], [520, 365]) - Math.sin(cursorP * Math.PI) * 55;
  const clicking = t >= 11.3 && t <= 11.85;
  const venusHover = t >= 10.75;
  const venusSelected = t >= 11.35;

  // Subtle camera zoom into browser at end of scene
  const camScale = interpolate(t, [durSec - 0.5, durSec], [1, 1.07], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <BrowserSceneShell
      sceneStartFrame={SCENE_FRAMES.scene2.from}
      theme="search"
      cameraScale={camScale}
    >
      <BrowserFrame
        activeTab="search"
        url="https://spacesearch.edu/cari-planet-cadangan"
        cursor={t >= 8.4 ? { x: cursorX, y: cursorY, clicking } : undefined}
      >
        <div
          style={{
            height: "100%",
            padding: "36px 52px",
            display: "flex",
            flexDirection: "column",
            gap: 26,
            background: "linear-gradient(180deg, #F8FAFC 0%, #EFF6FF 100%)",
          }}
        >
          {/* Search logo + input bar */}
          <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 16 }}>
            <div style={{ fontSize: 38, fontWeight: 900, color: "#0F172A", letterSpacing: -0.5 }}>
              <span style={{ color: "#0284C7" }}>Space</span>
              <span style={{ color: "#F97316" }}>Search</span>
            </div>
            <div
              style={{
                width: 920,
                height: 62,
                borderRadius: 31,
                backgroundColor: "#FFFFFF",
                border: "3px solid #38BDF8",
                boxShadow: "0 8px 24px rgba(2, 132, 199, 0.14)",
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                padding: "0 28px",
                fontSize: 26,
                fontWeight: 600,
                color: "#0F172A",
              }}
            >
              <div>
                <span style={{ marginRight: 14 }}>🔍</span>
                <span>
                  {typedText}
                  {showCaret ? "|" : ""}
                </span>
              </div>
              {isSearching && (
                <div
                  style={{
                    width: 26,
                    height: 26,
                    borderRadius: 13,
                    border: "4px solid #BAE6FD",
                    borderTopColor: "#0284C7",
                    rotate: `${(t * 540).toFixed(1)}deg`,
                  }}
                />
              )}
            </div>
          </div>

          {/* Loading shimmer text */}
          {isSearching && (
            <div style={{ textAlign: "center", fontSize: 22, fontWeight: 700, color: "#0284C7" }}>
              Menganalisis kelayakan planet tata surya...
            </div>
          )}

          {/* 3 Candidate Cards */}
          {t >= 4.55 && (
            <div style={{ display: "flex", gap: 28, justifyContent: "center", marginTop: 8 }}>
              {CANDIDATES.map((c, idx) => {
                const dtF = Math.max(0, frame - Math.round(c.appearSec * fps));
                const sp = spring({ frame: dtF, fps, config: { damping: 14, stiffness: 170 } });
                const op = interpolate(dtF / fps, [0, 0.25], [0, 1], { extrapolateRight: "clamp" });
                const isHover = idx === 0 && venusHover;
                const isSelected = idx === 0 && venusSelected;

                return (
                  <div
                    key={c.name}
                    style={{
                      width: 340,
                      borderRadius: 22,
                      backgroundColor: "#FFFFFF",
                      border: isHover ? `4px solid ${c.color}` : "2px solid #CBD5E1",
                      padding: "22px 22px",
                      display: "flex",
                      flexDirection: "column",
                      alignItems: "center",
                      textAlign: "center",
                      gap: 11,
                      opacity: op,
                      translate: isHover ? "0px -8px" : "0px 0px",
                      scale: `${(interpolate(sp, [0, 1], [0.75, 1]) * (isSelected ? 1.05 : isHover ? 1.02 : 1)).toFixed(3)}`,
                      boxShadow: isHover
                        ? "0 20px 42px rgba(249, 115, 22, 0.28)"
                        : "0 10px 24px rgba(15, 23, 42, 0.08)",
                    }}
                  >
                    <Img
                      src={staticFile(c.img)}
                      style={{
                        width: 144,
                        height: 144,
                        rotate: `${(t * (idx === 2 ? 4 : 8)).toFixed(1)}deg`,
                      }}
                    />
                    <div style={{ fontSize: 28, fontWeight: 900, color: "#0F172A" }}>{c.name}</div>
                    <div
                      style={{
                        backgroundColor: `${c.color}20`,
                        color: c.color,
                        fontSize: 18,
                        fontWeight: 800,
                        padding: "5px 14px",
                        borderRadius: 999,
                      }}
                    >
                      {c.tag}
                    </div>
                    <div style={{ fontSize: 19, color: "#475569", lineHeight: 1.35 }}>{c.desc}</div>
                    {isHover && (
                      <div style={{ fontSize: 16, fontWeight: 800, color: c.color, marginTop: 2 }}>
                        Klik untuk cek kelayakan →
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          )}
        </div>
      </BrowserFrame>
    </BrowserSceneShell>
  );
};
