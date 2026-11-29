import React from "react";
import { Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";

export type BrowserTab = "search" | "venus" | "mars" | "saturn";

type Props = {
  readonly activeTab: BrowserTab;
  readonly url: string;
  readonly stampSec?: number;
  readonly cursor?: { x: number; y: number; clicking?: boolean };
  readonly bgColor?: string;
  readonly children: React.ReactNode;
};

const TABS: Array<{ id: BrowserTab; label: string; dot: string }> = [
  { id: "search", label: "SpaceSearch", dot: "#38BDF8" },
  { id: "venus", label: "Venus — Profil", dot: "#F97316" },
  { id: "mars", label: "Mars — Profil", dot: "#EF4444" },
  { id: "saturn", label: "Saturnus — Profil", dot: "#EAB308" },
];

export const BrowserFrame: React.FC<Props> = ({
  activeTab,
  url,
  stampSec,
  cursor,
  bgColor = "#F8FAFC",
  children,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  let shakeX = 0;
  let shakeY = 0;
  let stampScale = 1;
  let stampOpacity = 0;

  if (stampSec !== undefined) {
    const stampFrame = Math.round(stampSec * fps);
    if (frame >= stampFrame) {
      const dt = frame - stampFrame;
      const dtSec = dt / fps;
      const sp = spring({
        frame: dt,
        fps,
        config: { damping: 12, stiffness: 220, mass: 0.7 },
      });
      stampScale = interpolate(sp, [0, 1], [2.4, 1]);
      stampOpacity = interpolate(dtSec, [0, 0.08], [0, 1], { extrapolateRight: "clamp" });
      if (dtSec < 0.3) {
        const decay = 1 - dtSec / 0.3;
        shakeX = Math.sin(dtSec * 85) * 10 * decay;
        shakeY = Math.cos(dtSec * 105) * 7 * decay;
      }
    }
  }

  return (
    <div
      style={{
        width: 1220,
        height: 740,
        borderRadius: 24,
        overflow: "hidden",
        backgroundColor: bgColor,
        boxShadow: "0 28px 70px rgba(2, 6, 23, 0.55)",
        border: "3px solid rgba(255,255,255,0.22)",
        display: "flex",
        flexDirection: "column",
        position: "relative",
        translate: `${shakeX.toFixed(1)}px ${shakeY.toFixed(1)}px`,
        fontFamily: "system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif",
      }}
    >
      {/* Top tab strip */}
      <div
        style={{
          height: 54,
          backgroundColor: "#0F172A",
          display: "flex",
          alignItems: "flex-end",
          padding: "0 20px",
          gap: 10,
        }}
      >
        <div style={{ display: "flex", gap: 8, alignItems: "center", height: 54, marginRight: 16 }}>
          <div style={{ width: 14, height: 14, borderRadius: 7, backgroundColor: "#EF4444" }} />
          <div style={{ width: 14, height: 14, borderRadius: 7, backgroundColor: "#F59E0B" }} />
          <div style={{ width: 14, height: 14, borderRadius: 7, backgroundColor: "#22C55E" }} />
        </div>

        {TABS.map((t) => {
          const isActive = t.id === activeTab;
          return (
            <div
              key={t.id}
              style={{
                height: 40,
                padding: "0 22px",
                borderTopLeftRadius: 12,
                borderTopRightRadius: 12,
                backgroundColor: isActive ? "#1E293B" : "#0F172A",
                color: isActive ? "#F8FAFC" : "#94A3B8",
                fontSize: 18,
                fontWeight: isActive ? 700 : 500,
                display: "flex",
                alignItems: "center",
                gap: 10,
                borderTop: isActive ? `3px solid ${t.dot}` : "3px solid transparent",
              }}
            >
              <div style={{ width: 10, height: 10, borderRadius: 5, backgroundColor: t.dot }} />
              {t.label}
            </div>
          );
        })}
      </div>

      {/* Address bar */}
      <div
        style={{
          height: 56,
          backgroundColor: "#1E293B",
          padding: "8px 22px",
          display: "flex",
          alignItems: "center",
          gap: 14,
          borderBottom: "1px solid rgba(148,163,184,0.2)",
        }}
      >
        <div style={{ color: "#94A3B8", fontSize: 20, fontWeight: 700, letterSpacing: 4 }}>
          ← → ↻
        </div>
        <div
          style={{
            flex: 1,
            height: 38,
            borderRadius: 19,
            backgroundColor: "#0F172A",
            border: "1px solid rgba(148,163,184,0.28)",
            display: "flex",
            alignItems: "center",
            padding: "0 18px",
            color: "#E2E8F0",
            fontSize: 18,
            fontWeight: 500,
          }}
        >
          <span style={{ color: "#22C55E", marginRight: 10 }}>🔒</span>
          {url}
        </div>
      </div>

      {/* Viewport */}
      <div style={{ flex: 1, position: "relative", overflow: "hidden" }}>
        {children}

        {/* Stamp Overlay */}
        {stampOpacity > 0 && (
          <div
            style={{
              position: "absolute",
              right: 28,
              top: 14,
              opacity: stampOpacity,
              scale: `${stampScale.toFixed(3)}`,
              pointerEvents: "none",
              filter: "drop-shadow(0 12px 24px rgba(220,38,38,0.45))",
            }}
          >
            <Img src={staticFile("assets_2d/svg/stamp_ditolak.svg")} style={{ width: 255 }} />
          </div>
        )}

        {/* Mouse Cursor */}
        {cursor && (
          <div
            style={{
              position: "absolute",
              left: cursor.x,
              top: cursor.y,
              pointerEvents: "none",
              zIndex: 50,
            }}
          >
            {cursor.clicking && (
              <div
                style={{
                  position: "absolute",
                  left: -18,
                  top: -18,
                  width: 48,
                  height: 48,
                  borderRadius: 24,
                  border: "4px solid #38BDF8",
                  opacity: 0.85,
                }}
              />
            )}
            <Img
              src={staticFile("assets_2d/svg/cursor_pointer.svg")}
              style={{ width: 42, height: 42, scale: cursor.clicking ? "0.86" : "1" }}
            />
          </div>
        )}
      </div>
    </div>
  );
};
