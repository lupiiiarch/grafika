import React from "react";
import { interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { getActiveLine } from "../data/timeline";

export const SubtitleOverlay: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const line = getActiveLine(frame);
  if (!line) return null;

  const t = frame / fps;
  const opacity = interpolate(
    t,
    [line.global_start_sec, line.global_start_sec + 0.12, line.global_end_sec - 0.12, line.global_end_sec],
    [0, 1, 1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        right: 0,
        bottom: 34,
        display: "flex",
        justifyContent: "center",
        pointerEvents: "none",
        opacity,
        zIndex: 40,
      }}
    >
      <div
        style={{
          maxWidth: 1180,
          backgroundColor: "rgba(15, 23, 42, 0.88)",
          border: "2px solid rgba(255, 255, 255, 0.18)",
          borderRadius: 20,
          padding: "14px 30px",
          textAlign: "center",
          boxShadow: "0 12px 30px rgba(0, 0, 0, 0.45)",
          fontFamily: "system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif",
        }}
      >
        <span
          style={{
            color: "#F8FAFC",
            fontSize: 28,
            fontWeight: 600,
            lineHeight: 1.32,
          }}
        >
          {line.text}
        </span>
      </div>
    </div>
  );
};
