import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { getActiveLine } from "../data/timeline";

export const KineticBadge: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const line = getActiveLine(frame);
  if (!line || !line.kinetic_text) return null;

  const startF = Math.round(line.global_start_sec * fps);
  const dt = Math.max(0, frame - startF);
  const sp = spring({ frame: dt, fps, config: { damping: 15, stiffness: 180 } });
  const scale = interpolate(sp, [0, 1], [0.75, 1]);
  const opacity = interpolate(dt / fps, [0, 0.16], [0, 1], { extrapolateRight: "clamp" });

  const isReject = line.kinetic_text.includes("DITOLAK");
  const accent = isReject ? "#EF4444" : "#38BDF8";

  return (
    <div
      style={{
        position: "absolute",
        top: 26,
        left: 0,
        right: 0,
        display: "flex",
        justifyContent: "center",
        pointerEvents: "none",
        zIndex: 35,
        opacity,
        scale: `${scale.toFixed(3)}`,
      }}
    >
      <div
        style={{
          backgroundColor: "rgba(15, 23, 42, 0.88)",
          border: `3px solid ${accent}`,
          borderRadius: 999,
          padding: "10px 30px",
          color: "#FFFFFF",
          fontSize: 32,
          fontWeight: 900,
          letterSpacing: 1.5,
          boxShadow: "0 10px 26px rgba(0, 0, 0, 0.35)",
          fontFamily: "system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif",
        }}
      >
        {line.kinetic_text}
      </div>
    </div>
  );
};
