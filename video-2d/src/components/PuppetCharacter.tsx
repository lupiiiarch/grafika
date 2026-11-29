import React from "react";
import { Img, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import {
  getActiveLine,
  getBlinkAmount,
  getHybridPoseState,
  getVisemeAtFrame,
  HybridPoseId,
  LEO_POSES,
  MIA_POSES,
  SpeakerName,
} from "../data/timeline";

type Props = {
  readonly character: "leo" | "mia";
  readonly globalFrame?: number;
  readonly scale?: number;
  readonly showSweat?: boolean;
  readonly cropWaistUp?: boolean;
  readonly overridePreset?: string;
};

export const PuppetCharacter: React.FC<Props> = ({
  character,
  globalFrame,
  scale = 0.65,
  showSweat = false,
  cropWaistUp = false,
  overridePreset,
}) => {
  const localFrame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const f = globalFrame ?? localFrame;

  const poseSet = character === "leo" ? LEO_POSES : MIA_POSES;
  const speakerName: SpeakerName = character === "leo" ? "Leo" : "Mia";
  const { canvas, poses } = poseSet;

  const activeLine = getActiveLine(f);
  const isSpeaking = activeLine?.speaker === speakerName;
  const viseme = getVisemeAtFrame(speakerName, f);
  const blink = getBlinkAmount(speakerName, f);
  const motion = getHybridPoseState(speakerName, f, overridePreset);

  const visibleHeight = cropWaistUp ? Math.round(canvas.height * 0.62) : canvas.height;
  const sweatCycle = ((f / fps) % 1.2) / 1.2;

  const renderPoseLayer = (poseId: HybridPoseId, layerOpacity: number) => {
    const meta = poses[poseId] ?? poses.idle_talk;
    const { body, head, face } = meta;

    const effectiveViseme =
      viseme !== "X" ? viseme : meta.has_teeth_cleaned ? "A" : null;
    const headImgSrc =
      effectiveViseme !== null
        ? staticFile(head.mouthless_file)
        : staticFile(head.file);

    const mouthW = Math.max(46, face.mouth_head_local.width + 6);
    const mouthH = Math.max(30, face.mouth_head_local.height + 6);
    const headAngle = motion.headTiltDeg * meta.head_tilt_scale;

    const sweatBaseX = face.viewer_right_eye_head_local.cx + 30;
    const sweatBaseY = face.viewer_right_eye_head_local.cy - 6;

    return (
      <div
        key={poseId}
        style={{
          position: "absolute",
          inset: 0,
          opacity: layerOpacity,
        }}
      >
        {/* Upper/Lower Body */}
        <Img
          src={staticFile(body.file)}
          style={{
            position: "absolute",
            left: body.x,
            top: body.y,
            width: body.width,
            height: body.height,
            zIndex: 1,
          }}
        />

        {/* Articulated Head + Lip-sync Mouth + Eye Blinks */}
        <div
          style={{
            position: "absolute",
            left: head.x,
            top: head.y,
            width: head.width,
            height: head.height,
            zIndex: 2,
            transformOrigin: `${head.pivot_local.x}px ${head.pivot_local.y}px`,
            rotate: `${headAngle.toFixed(2)}deg`,
          }}
        >
          <Img
            src={headImgSrc}
            style={{
              width: head.width,
              height: head.height,
              display: "block",
            }}
          />

          {effectiveViseme !== null && (
            <Img
              src={staticFile(`assets_2d/rig/mouths/mouth_${effectiveViseme}.svg`)}
              style={{
                position: "absolute",
                left: face.mouth_head_local.cx - mouthW / 2,
                top: face.mouth_head_local.cy - mouthH / 2,
                width: mouthW,
                height: mouthH,
              }}
            />
          )}

          {blink > 0.05 && (
            <svg
              width={head.width}
              height={head.height}
              viewBox={`0 0 ${head.width} ${head.height}`}
              style={{ position: "absolute", inset: 0, pointerEvents: "none" }}
            >
              {[face.viewer_left_eye_head_local, face.viewer_right_eye_head_local].map(
                (eye, idx) => {
                  const lidH = eye.ry * 2 * blink;
                  return (
                    <g key={idx}>
                      <ellipse
                        cx={eye.cx}
                        cy={eye.cy - eye.ry + lidH * 0.5}
                        rx={eye.rx}
                        ry={Math.max(2, lidH * 0.58)}
                        fill={face.skin_color_hex}
                      />
                      {blink > 0.7 && (
                        <path
                          d={`M ${eye.cx - eye.rx + 3} ${eye.cy + 2} Q ${eye.cx} ${eye.cy + 12} ${eye.cx + eye.rx - 3} ${eye.cy + 2}`}
                          fill="none"
                          stroke="#4B2819"
                          strokeWidth={3.5}
                          strokeLinecap="round"
                        />
                      )}
                    </g>
                  );
                }
              )}
            </svg>
          )}

          {showSweat && (
            <svg
              width={head.width}
              height={head.height}
              viewBox={`0 0 ${head.width} ${head.height}`}
              style={{ position: "absolute", inset: 0, pointerEvents: "none" }}
            >
              <g
                transform={`translate(${sweatBaseX}, ${sweatBaseY + sweatCycle * 34})`}
                opacity={Math.max(0, 1 - Math.abs(sweatCycle - 0.5) * 1.6)}
              >
                <path
                  d="M0 0 C-8 13 -11 22 0 26 C11 22 8 13 0 0 Z"
                  fill="#38BDF8"
                  stroke="#0284C7"
                  strokeWidth={2}
                />
              </g>
            </svg>
          )}
        </div>
      </div>
    );
  };

  return (
    <div
      style={{
        width: canvas.width * scale,
        height: visibleHeight * scale,
        overflow: "visible",
        clipPath: cropWaistUp ? "inset(-400px -400px 0px -400px)" : undefined,
        position: "relative",
        filter: isSpeaking
          ? "drop-shadow(0 12px 24px rgba(15, 23, 42, 0.35)) brightness(1.03)"
          : "drop-shadow(0 8px 16px rgba(15, 23, 42, 0.25)) brightness(0.93)",
      }}
    >
      <div
        style={{
          width: canvas.width,
          height: canvas.height,
          position: "relative",
          transform: `scale(${scale})`,
          transformOrigin: "top left",
        }}
      >
        <div
          style={{
            position: "absolute",
            inset: 0,
            transformOrigin: `${canvas.anchor_cx}px ${canvas.ground_y}px`,
            transform: `translateY(${motion.bodyBobY.toFixed(2)}px) rotate(${motion.bodyTiltDeg.toFixed(2)}deg) scale(${motion.scaleX.toFixed(4)}, ${(motion.scaleY * motion.breathScaleY).toFixed(4)})`,
          }}
        >
          {motion.prevPose !== null &&
            motion.blendProgress < 1 &&
            renderPoseLayer(motion.prevPose, 1 - motion.blendProgress)}
          {renderPoseLayer(
            motion.currentPose,
            motion.prevPose !== null ? motion.blendProgress : 1
          )}
        </div>
      </div>
    </div>
  );
};
