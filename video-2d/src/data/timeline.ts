import dialogueRaw from "./dialogue.json";
import leoPosesRaw from "./leoPoses.json";
import leoRigRaw from "./leoRig.json";
import miaPosesRaw from "./miaPoses.json";
import miaRigRaw from "./miaRig.json";
import scenesRaw from "./scenes.json";
import visemesRaw from "./visemes.json";

export const FPS = 60;
export const TOTAL_FRAMES = 7476;

export type SpeakerName = "Leo" | "Mia";
export type VisemeCode = "X" | "A" | "B" | "C" | "D" | "E" | "F" | "shocked";

export type DialogueLine = {
  id: number;
  scene: number;
  audio_file: string;
  speaker: SpeakerName;
  emotion: string;
  character_sprite: string;
  local_start_sec: number;
  local_end_sec: number;
  global_start_sec: number;
  global_end_sec: number;
  kinetic_text: string;
  sfx_cue: string | null;
  text: string;
};

export type RigPart = {
  file: string;
  x: number;
  y: number;
  width: number;
  height: number;
  pivot_global: { x: number; y: number };
  pivot_local: { x: number; y: number };
  parent: string | null;
  z_index: number;
};

export type EyeBox = { cx: number; cy: number; rx: number; ry: number };

export type CharacterRig = {
  character: "leo" | "mia";
  canvas: { width: number; height: number };
  full_apose: string;
  head_mouthless: string;
  parts: Record<
    | "leg_r"
    | "leg_l"
    | "arm_r_upper"
    | "arm_l_upper"
    | "torso"
    | "arm_r_lower"
    | "arm_l_lower"
    | "head",
    RigPart
  >;
  face: {
    left_eye_head_local: EyeBox;
    right_eye_head_local: EyeBox;
    mouth_head_local: { cx: number; cy: number; width: number; height: number };
    skin_color_hex: string;
  };
};

type VisemeSpan = { viseme: VisemeCode; start_frame: number; end_frame: number };
type BlinkWindow = { start_sec: number; end_sec: number };
type VisemeLineInfo = {
  id: number;
  scene: number;
  speaker: SpeakerName;
  emotion: string;
  gesture_preset: string;
  start_frame: number;
  end_frame: number;
};

export type LeoPoseId = "idle_talk" | "hot_tired" | "think" | "shocked";
export type MiaPoseId = "idle_talk" | "explain" | "warn" | "warm";
export type HybridPoseId = LeoPoseId | MiaPoseId;

export type HybridPoseMeta = {
  pose: HybridPoseId;
  facing: "left" | "right";
  hand_touches_head: boolean;
  head_tilt_scale: number;
  has_teeth_cleaned: boolean;
  full: string;
  body: { file: string; x: number; y: number; width: number; height: number };
  head: {
    file: string;
    mouthless_file: string;
    x: number;
    y: number;
    width: number;
    height: number;
    pivot_global: { x: number; y: number };
    pivot_local: { x: number; y: number };
  };
  face: {
    viewer_left_eye_head_local: EyeBox;
    viewer_right_eye_head_local: EyeBox;
    mouth_head_local: { cx: number; cy: number; width: number; height: number };
    skin_color_hex: string;
  };
};

export type CharacterPoseSet = {
  character: "leo" | "mia";
  facing: "left" | "right";
  canvas: { width: number; height: number; anchor_cx: number; ground_y: number };
  poses: Record<string, HybridPoseMeta>;
};

export const DIALOGUE_LINES = dialogueRaw as DialogueLine[];
export const LEO_RIG = leoRigRaw as CharacterRig;
export const MIA_RIG = miaRigRaw as CharacterRig;
export const LEO_POSES = leoPosesRaw as CharacterPoseSet;
export const MIA_POSES = miaPosesRaw as CharacterPoseSet;
export const SCENE_META = scenesRaw as Array<{
  scene: number;
  title: string;
  file: string;
  start_sec: number;
  end_sec: number;
  duration_sec: number;
}>;

const VISEMES = visemesRaw as {
  fps: number;
  total_frames: number;
  blinks: Record<SpeakerName, BlinkWindow[]>;
  lines: VisemeLineInfo[];
  viseme_spans: Record<SpeakerName, VisemeSpan[]>;
};

export const SCENE_FRAMES = {
  scene1: { from: 0, duration: 1340 },
  scene2: { from: 1340, duration: 754 },
  scene3: { from: 2094, duration: 1422 },
  scene4: { from: 3516, duration: 1450 },
  scene5: { from: 4966, duration: 1261 },
  scene6: { from: 6227, duration: 1249 },
} as const;

export const getActiveLine = (globalFrame: number): DialogueLine | null => {
  const t = globalFrame / FPS;
  for (const line of DIALOGUE_LINES) {
    if (t >= line.global_start_sec && t < line.global_end_sec) {
      return line;
    }
  }
  if (globalFrame >= TOTAL_FRAMES - 1) {
    return DIALOGUE_LINES[DIALOGUE_LINES.length - 1];
  }
  return null;
};

export const getActiveVisemeLine = (globalFrame: number): VisemeLineInfo | null => {
  for (const l of VISEMES.lines) {
    if (globalFrame >= l.start_frame && globalFrame < l.end_frame) {
      return l;
    }
  }
  return null;
};

export const getVisemeAtFrame = (speaker: SpeakerName, globalFrame: number): VisemeCode => {
  const spans = VISEMES.viseme_spans[speaker];
  let lo = 0;
  let hi = spans.length - 1;
  while (lo <= hi) {
    const mid = (lo + hi) >> 1;
    const s = spans[mid];
    if (globalFrame < s.start_frame) {
      hi = mid - 1;
    } else if (globalFrame >= s.end_frame) {
      lo = mid + 1;
    } else {
      return s.viseme;
    }
  }
  return "X";
};

export const getBlinkAmount = (speaker: SpeakerName, globalFrame: number): number => {
  const t = globalFrame / FPS;
  const list = VISEMES.blinks[speaker];
  for (const b of list) {
    if (t >= b.start_sec && t <= b.end_sec) {
      const mid = (b.start_sec + b.end_sec) * 0.5;
      const half = (b.end_sec - b.start_sec) * 0.5;
      return Math.max(0, 1 - Math.abs(t - mid) / half);
    }
  }
  return 0;
};

export type RigPose = {
  head: number;
  torsoTilt: number;
  arm_r_upper: number;
  arm_r_lower: number;
  arm_l_upper: number;
  arm_l_lower: number;
  torsoBobY: number;
  breathScaleY: number;
};

const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
const smoothstep = (edge0: number, edge1: number, x: number) => {
  const t = clamp01((x - edge0) / (edge1 - edge0));
  return t * t * (3 - 2 * t);
};
const mixNum = (a: number, b: number, t: number) => a + (b - a) * t;

const computePresetPose = (
  preset: string,
  speaker: SpeakerName,
  globalFrame: number,
  lineSec: number,
  isTalking: boolean
): RigPose => {
  const t = globalFrame / FPS;
  const breath = Math.sin(t * 2.0); // calm ~0.32Hz breathing
  const talkAccent = isTalking ? Math.sin(t * 3.4) * 1.6 : 0;
  const baseBob = breath * -1.4 + (isTalking ? Math.sin(t * 3.6) * -1.1 : 0);

  // Relaxed resting arm angles tuned to Leo & Mia's A-pose geometry
  const restR = speaker === "Leo" ? -26 : -7;
  const restL = speaker === "Leo" ? 26 : 7;
  const restLoR = speaker === "Leo" ? 13 : 6;
  const restLoL = speaker === "Leo" ? -13 : -6;

  // Occasional single natural head nod (every ~3.4s)
  const nodPhase = (t + (speaker === "Leo" ? 0.6 : 1.9)) % 3.4;
  const singleNod = nodPhase < 0.65 ? Math.sin((nodPhase / 0.65) * Math.PI) * 3.2 : 0;

  switch (preset) {
    case "cough_fan": {
      // Phase 1 (0..2.6s): fan near face gently 2-3 times; Phase 2 (2.6s+): open gesture pointing at polluted street
      const fanWeight = 1 - smoothstep(2.3, 3.0, lineSec);
      const raiseIn = smoothstep(0.0, 0.45, lineSec);
      const fanWave = Math.sin(lineSec * Math.PI * 3.6) * 10 * raiseIn;
      const fanArmR = mixNum(restR, 34, raiseIn);
      const fanArmLoR = mixNum(restLoR, 62 + fanWave, raiseIn);

      const explainIn = smoothstep(2.4, 3.1, lineSec);
      const explainArmR = mixNum(restR, 28 + Math.sin(t * 2.2) * 3, explainIn);
      const explainArmLoR = mixNum(restLoR, 18 + Math.sin(t * 2.2) * 4, explainIn);

      return {
        head: mixNum(-2 + Math.sin(lineSec * 5.0) * 2.5, -3 + talkAccent, 1 - fanWeight),
        torsoTilt: mixNum(-1.8, 1.5, 1 - fanWeight),
        arm_r_upper: mixNum(explainArmR, fanArmR, fanWeight),
        arm_r_lower: mixNum(explainArmLoR, fanArmLoR, fanWeight),
        arm_l_upper: restL + breath * 1.0,
        arm_l_lower: restLoL,
        torsoBobY: baseBob,
        breathScaleY: 1 + breath * 0.006,
      };
    }

    case "think_chin": {
      const enter = smoothstep(0.0, 0.55, lineSec);
      return {
        head: mixNum(0, 5.5, enter) + Math.sin(t * 1.4) * 1.2,
        torsoTilt: mixNum(0, 1.8, enter),
        arm_r_upper: mixNum(restR, 30, enter),
        arm_r_lower: mixNum(restLoR, 74, enter) + Math.sin(t * 1.5) * 1.5,
        arm_l_upper: restL + breath * 0.8,
        arm_l_lower: restLoL,
        torsoBobY: baseBob,
        breathScaleY: 1 + breath * 0.005,
      };
    }

    case "wave_hi": {
      // Raise -> 2 gentle friendly waves -> relax cleanly into open conversational pose
      const raise = smoothstep(0.0, 0.45, lineSec);
      const lowerBack = 1 - smoothstep(1.9, 2.5, lineSec);
      const active = raise * lowerBack;
      const waveSwing = Math.sin(lineSec * Math.PI * 3.0) * 11 * active;

      if (speaker === "Leo") {
        return {
          head: -3 * active + talkAccent,
          torsoTilt: -1.6 * active + 1.0,
          arm_r_upper: mixNum(restR, 42, active),
          arm_r_lower: mixNum(restLoR, 40 + waveSwing, active),
          arm_l_upper: restL + breath * 1.0,
          arm_l_lower: restLoL,
          torsoBobY: baseBob,
          breathScaleY: 1 + breath * 0.006,
        };
      }
      return {
        head: 3 * active + talkAccent,
        torsoTilt: 1.6 * active - 1.0,
        arm_r_upper: restR - breath * 1.0,
        arm_r_lower: restLoR,
        arm_l_upper: mixNum(restL, -42, active),
        arm_l_lower: mixNum(restLoL, -40 - waveSwing, active),
        torsoBobY: baseBob,
        breathScaleY: 1 + breath * 0.006,
      };
    }

    case "point_explain": {
      // Smooth inward pointing toward browser with calm conversational emphasis
      const enter = smoothstep(0.0, 0.45, lineSec);
      const emphasis = Math.sin(t * 2.5) * 3.5 * enter;
      if (speaker === "Leo") {
        return {
          head: -3.5 * enter + talkAccent,
          torsoTilt: 2.2 * enter,
          arm_r_upper: restR,
          arm_r_lower: restLoR,
          arm_l_upper: mixNum(restL, -42, enter) + emphasis * 0.6,
          arm_l_lower: mixNum(restLoL, -22, enter) + emphasis,
          torsoBobY: baseBob,
          breathScaleY: 1 + breath * 0.006,
        };
      }
      return {
        head: 3.5 * enter + talkAccent,
        torsoTilt: -2.2 * enter,
        arm_r_upper: mixNum(restR, 42, enter) + emphasis * 0.6,
        arm_r_lower: mixNum(restLoR, 22, enter) + emphasis,
        arm_l_upper: restL,
        arm_l_lower: restLoL,
        torsoBobY: baseBob,
        breathScaleY: 1 + breath * 0.006,
      };
    }

    case "shocked_hands_up": {
      // Natural crisp surprise recoil in 0.28s, then steady expressive disbelief (NOT flapping!)
      const snap = smoothstep(0.0, 0.28, lineSec);
      const settle = 1 - 0.22 * smoothstep(0.28, 0.85, lineSec);
      const recoil = lineSec < 0.55 ? Math.sin((lineSec / 0.55) * Math.PI) * -4.0 : 0;
      const microBreath = Math.sin(t * 2.8) * 1.8;
      return {
        head: (speaker === "Leo" ? -2.5 : 2.5) * snap + Math.sin(t * 3.5) * 1.2,
        torsoTilt: (speaker === "Leo" ? -2.0 : 2.0) * snap,
        arm_r_upper: mixNum(restR, 38 * settle + microBreath, snap),
        arm_r_lower: mixNum(restLoR, 56 * settle + microBreath, snap),
        arm_l_upper: mixNum(restL, -38 * settle - microBreath, snap),
        arm_l_lower: mixNum(restLoL, -56 * settle - microBreath, snap),
        torsoBobY: baseBob + recoil,
        breathScaleY: 1 + breath * 0.006,
      };
    }

    case "warm_nod": {
      const enter = smoothstep(0.0, 0.5, lineSec);
      return {
        head: 2.0 * enter + singleNod + Math.sin(t * 1.6) * 1.4,
        torsoTilt: -1.2 * enter,
        arm_r_upper: mixNum(restR, restR + 6, enter),
        arm_r_lower: mixNum(restLoR, 22, enter),
        arm_l_upper: mixNum(restL, restL - 6, enter),
        arm_l_lower: mixNum(restLoL, -22, enter),
        torsoBobY: baseBob * 0.8,
        breathScaleY: 1 + breath * 0.005,
      };
    }

    case "nod_listen":
      return {
        head: (speaker === "Leo" ? -2.2 : 2.2) + singleNod + Math.sin(t * 1.2) * 0.8,
        torsoTilt: speaker === "Leo" ? 1.0 : -1.0,
        arm_r_upper: restR + breath * 0.8,
        arm_r_lower: restLoR,
        arm_l_upper: restL - breath * 0.8,
        arm_l_lower: restLoL,
        torsoBobY: breath * -1.1,
        breathScaleY: 1 + breath * 0.004,
      };

    default:
      return {
        head: Math.sin(t * 1.1) * 1.2 + singleNod * 0.5,
        torsoTilt: Math.sin(t * 0.8) * 0.6,
        arm_r_upper: restR + breath * 0.8,
        arm_r_lower: restLoR,
        arm_l_upper: restL - breath * 0.8,
        arm_l_lower: restLoL,
        torsoBobY: breath * -1.1,
        breathScaleY: 1 + breath * 0.004,
      };
  }
};

const getPresetForSpeakerAt = (
  speaker: SpeakerName,
  f: number
): { preset: string; lineSec: number; isTalking: boolean } => {
  const line = getActiveVisemeLine(f);
  if (!line) {
    return { preset: "idle", lineSec: 0, isTalking: false };
  }
  const lineSec = Math.max(0, (f - line.start_frame) / FPS);
  if (line.speaker === speaker) {
    return { preset: line.gesture_preset, lineSec, isTalking: true };
  }
  return { preset: "nod_listen", lineSec, isTalking: false };
};

const getBlendedPoseAt = (speaker: SpeakerName, f: number): RigPose => {
  const cur = getPresetForSpeakerAt(speaker, f);
  const curPose = computePresetPose(cur.preset, speaker, f, cur.lineSec, cur.isTalking);
  const blendFrames = 20; // ~0.33s smooth ease between gestures
  const prev = getPresetForSpeakerAt(speaker, Math.max(0, f - blendFrames));
  if (cur.preset === prev.preset) {
    return curPose;
  }
  let mix = 1;
  for (let back = 1; back <= blendFrames; back++) {
    const p = getPresetForSpeakerAt(speaker, Math.max(0, f - back));
    if (p.preset !== cur.preset) {
      const u = back / blendFrames;
      mix = u * u * (3 - 2 * u); // cubic smoothstep
      break;
    }
  }
  const prevPose = computePresetPose(prev.preset, speaker, f, prev.lineSec, prev.isTalking);
  return {
    head: mixNum(prevPose.head, curPose.head, mix),
    torsoTilt: mixNum(prevPose.torsoTilt, curPose.torsoTilt, mix),
    arm_r_upper: mixNum(prevPose.arm_r_upper, curPose.arm_r_upper, mix),
    arm_r_lower: mixNum(prevPose.arm_r_lower, curPose.arm_r_lower, mix),
    arm_l_upper: mixNum(prevPose.arm_l_upper, curPose.arm_l_upper, mix),
    arm_l_lower: mixNum(prevPose.arm_l_lower, curPose.arm_l_lower, mix),
    torsoBobY: mixNum(prevPose.torsoBobY, curPose.torsoBobY, mix),
    breathScaleY: mixNum(prevPose.breathScaleY, curPose.breathScaleY, mix),
  };
};

export const getSmoothedRigPose = (speaker: SpeakerName, globalFrame: number): RigPose => {
  const base = getBlendedPoseAt(speaker, globalFrame);
  // Overlapping action / follow-through lag: head trails torso by 4 frames (~67ms), forearms trail upper arms by 5 frames (~83ms)
  const headLag = getBlendedPoseAt(speaker, Math.max(0, globalFrame - 4));
  const armLag = getBlendedPoseAt(speaker, Math.max(0, globalFrame - 5));
  return {
    ...base,
    head: headLag.head,
    arm_r_lower: armLag.arm_r_lower,
    arm_l_lower: armLag.arm_l_lower,
  };
};

export type HybridPoseState = {
  currentPose: HybridPoseId;
  prevPose: HybridPoseId | null;
  blendProgress: number; // 1 = settled, < 1 = cross-dissolving
  bodyBobY: number;
  bodyTiltDeg: number;
  headTiltDeg: number;
  scaleX: number;
  scaleY: number;
  breathScaleY: number;
};

const mapPresetToHybridPose = (
  speaker: SpeakerName,
  preset: string
): HybridPoseId => {
  if (speaker === "Leo") {
    switch (preset) {
      case "cough_fan":
      case "hot_tired":
        return "hot_tired";
      case "think_chin":
      case "think":
        return "think";
      case "shocked_hands_up":
      case "shocked":
        return "shocked";
      default:
        return "idle_talk";
    }
  }
  switch (preset) {
    case "point_explain":
    case "explain":
      return "explain";
    case "shocked_hands_up":
    case "cough_fan":
    case "warn":
      return "warn";
    case "wave_hi":
    case "warm_nod":
    case "warm":
      return "warm";
    default:
      return "idle_talk";
  }
};

const getHybridIntentAt = (
  speaker: SpeakerName,
  f: number,
  overridePreset?: string
): { pose: HybridPoseId; isTalking: boolean; isListening: boolean; lineSec: number } => {
  if (overridePreset) {
    return {
      pose: mapPresetToHybridPose(speaker, overridePreset),
      isTalking: false,
      isListening: true,
      lineSec: 0,
    };
  }
  const line = getActiveVisemeLine(f);
  if (!line) {
    return { pose: "idle_talk", isTalking: false, isListening: false, lineSec: 0 };
  }
  const lineSec = Math.max(0, (f - line.start_frame) / FPS);
  if (line.speaker === speaker) {
    return {
      pose: mapPresetToHybridPose(speaker, line.gesture_preset),
      isTalking: true,
      isListening: false,
      lineSec,
    };
  }
  return {
    pose: "idle_talk",
    isTalking: false,
    isListening: true,
    lineSec,
  };
};

const computeOrganicOffsets = (
  speaker: SpeakerName,
  f: number,
  overridePreset?: string
) => {
  const t = f / FPS;
  const intent = getHybridIntentAt(speaker, f, overridePreset);
  const breathPhase = t * 1.85 + (speaker === "Leo" ? 0 : 1.15);
  const breath = Math.sin(breathPhase);

  // Occasional single attentive nod every ~3.4s
  const nodPeriod = (t + (speaker === "Leo" ? 0.5 : 1.8)) % 3.4;
  const nodWave = nodPeriod < 0.65 ? Math.sin((nodPeriod / 0.65) * Math.PI) : 0;

  // Base subtle stance tilt facing conversation partner
  let targetBodyTilt = speaker === "Leo" ? 0.5 : -0.5;
  let targetHeadTilt = 0;
  let poseDipY = 0;

  if (intent.pose === "hot_tired") {
    targetBodyTilt = -0.9;
    targetHeadTilt = 1.8 + Math.sin(t * 2.2) * 1.1;
    poseDipY = 1.6;
  } else if (intent.pose === "think") {
    targetBodyTilt = 0.8;
    targetHeadTilt = -2.2 + Math.sin(t * 1.5) * 1.0;
  } else if (intent.pose === "shocked") {
    const snap = smoothstep(0, 0.25, intent.lineSec);
    targetBodyTilt = (speaker === "Leo" ? -1.4 : 1.4) * snap;
    targetHeadTilt = (speaker === "Leo" ? -1.8 : 1.8) * snap + Math.sin(t * 2.8) * 0.8;
    poseDipY = intent.lineSec < 0.45 ? -2.4 * Math.sin((intent.lineSec / 0.45) * Math.PI) : 0;
  } else if (intent.pose === "explain") {
    targetBodyTilt = -0.8;
    targetHeadTilt = -1.6 + Math.sin(t * 2.4) * 1.3;
  } else if (intent.pose === "warn") {
    targetBodyTilt = -1.1;
    targetHeadTilt = -1.2 + Math.sin(t * 2.1) * 1.0;
  } else if (intent.pose === "warm") {
    targetBodyTilt = -0.6;
    targetHeadTilt = 1.8 + nodWave * 2.0;
  }

  const talkAccent = intent.isTalking ? Math.sin(t * 3.1) * 1.45 : 0;
  const listenNod = intent.isListening ? nodWave * 2.8 : nodWave * 1.2;
  const bobTalk = intent.isTalking ? Math.sin(t * 3.3) * -0.9 : 0;

  return {
    pose: intent.pose,
    bodyTiltDeg: targetBodyTilt + Math.sin(t * 1.2) * 0.45,
    headTiltDeg: targetHeadTilt + talkAccent + listenNod,
    bodyBobY: breath * -1.4 + bobTalk + poseDipY,
    breathScaleY: 1 + breath * 0.0055,
  };
};

export const getHybridPoseState = (
  speaker: SpeakerName,
  globalFrame: number,
  overridePreset?: string
): HybridPoseState => {
  const BLEND_FRAMES = 12; // 0.20s smooth crossfade
  const SETTLE_FRAMES = 20; // 0.33s damped squash-and-stretch settle

  const curr = computeOrganicOffsets(speaker, globalFrame, overridePreset);

  let prevPose: HybridPoseId | null = null;
  let framesSinceChange = SETTLE_FRAMES;

  for (let back = 1; back <= SETTLE_FRAMES; back++) {
    const past = getHybridIntentAt(speaker, Math.max(0, globalFrame - back), overridePreset);
    if (past.pose !== curr.pose) {
      prevPose = past.pose;
      framesSinceChange = back;
      break;
    }
  }

  const blendProgress =
    prevPose !== null && framesSinceChange < BLEND_FRAMES
      ? smoothstep(0, 1, framesSinceChange / BLEND_FRAMES)
      : 1;

  // Gentle damped bounce when swapping pose so transitions carry real physical weight
  let squash = 0;
  if (prevPose !== null && framesSinceChange < SETTLE_FRAMES) {
    const u = framesSinceChange / SETTLE_FRAMES;
    squash = Math.sin(u * Math.PI * 1.5) * Math.exp(-u * 3.2) * 0.022;
  }

  // Smooth body motion across transitions + 5-frame follow-through lag on head
  const lag5 = computeOrganicOffsets(speaker, Math.max(0, globalFrame - 5), overridePreset);
  const lag10 = computeOrganicOffsets(speaker, Math.max(0, globalFrame - 10), overridePreset);

  return {
    currentPose: curr.pose,
    prevPose: blendProgress < 1 ? prevPose : null,
    blendProgress,
    bodyBobY: (curr.bodyBobY + lag10.bodyBobY) * 0.5,
    bodyTiltDeg: (curr.bodyTiltDeg + lag10.bodyTiltDeg) * 0.5,
    headTiltDeg: lag5.headTiltDeg,
    scaleX: 1 + squash,
    scaleY: 1 - squash,
    breathScaleY: curr.breathScaleY,
  };
};
