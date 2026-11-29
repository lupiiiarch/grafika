import React from "react";
import { Audio } from "@remotion/media";
import { AbsoluteFill, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { KineticBadge } from "./components/KineticBadge";
import { SubtitleOverlay } from "./components/SubtitleOverlay";
import { FPS, SCENE_FRAMES, TOTAL_FRAMES } from "./data/timeline";
import { Scene1CityPollution } from "./scenes/Scene1CityPollution";
import { Scene2BrowserSearch } from "./scenes/Scene2BrowserSearch";
import { Scene3VenusTab } from "./scenes/Scene3VenusTab";
import { Scene4MarsTab } from "./scenes/Scene4MarsTab";
import { Scene5SaturnTab } from "./scenes/Scene5SaturnTab";
import { Scene6GreenEnding } from "./scenes/Scene6GreenEnding";

const BgmTrack: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const vol = interpolate(
    frame,
    [0, 1.0 * fps, TOTAL_FRAMES - 1.5 * fps, TOTAL_FRAMES],
    [0, 0.13, 0.13, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );
  return <Audio src={staticFile("assets_2d/bgm/bgm_upbeat_soft.mp3")} volume={vol} />;
};

const SFX_CUES_SEC: Array<{ fromSec: number; durSec: number; file: string; volume: number }> = [
  { fromSec: 0.0, durSec: 0.8, file: "assets_2d/sfx/sfx_whoosh.mp3", volume: 0.42 },
  { fromSec: 21.5, durSec: 0.5, file: "assets_2d/sfx/sfx_click.mp3", volume: 0.5 },
  { fromSec: 22.75, durSec: 2.75, file: "assets_2d/sfx/sfx_typing.mp3", volume: 0.32 },
  { fromSec: 33.7, durSec: 0.5, file: "assets_2d/sfx/sfx_click.mp3", volume: 0.55 },
  { fromSec: 40.5, durSec: 1.75, file: "assets_2d/sfx/sfx_alarm_sizzle.mp3", volume: 0.4 },
  { fromSec: 56.5, durSec: 0.65, file: "assets_2d/sfx/sfx_stamp.mp3", volume: 0.6 },
  { fromSec: 58.65, durSec: 0.5, file: "assets_2d/sfx/sfx_click.mp3", volume: 0.55 },
  { fromSec: 68.6, durSec: 2.5, file: "assets_2d/sfx/sfx_wind.mp3", volume: 0.28 },
  { fromSec: 80.8, durSec: 0.65, file: "assets_2d/sfx/sfx_stamp.mp3", volume: 0.6 },
  { fromSec: 82.8, durSec: 0.5, file: "assets_2d/sfx/sfx_click.mp3", volume: 0.55 },
  { fromSec: 95.9, durSec: 1.25, file: "assets_2d/sfx/sfx_cartoon_fall.mp3", volume: 0.45 },
  { fromSec: 98.5, durSec: 2.5, file: "assets_2d/sfx/sfx_wind.mp3", volume: 0.28 },
  { fromSec: 102.35, durSec: 0.65, file: "assets_2d/sfx/sfx_stamp.mp3", volume: 0.6 },
  { fromSec: 103.8, durSec: 0.8, file: "assets_2d/sfx/sfx_whoosh.mp3", volume: 0.42 },
  { fromSec: 104.3, durSec: 2.0, file: "assets_2d/sfx/sfx_chime_warm.mp3", volume: 0.42 },
  { fromSec: 120.8, durSec: 2.0, file: "assets_2d/sfx/sfx_chime_warm.mp3", volume: 0.48 },
];

export const MainVideo: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#0F172A" }}>
      {/* Visual Scene Timeline */}
      <Sequence from={SCENE_FRAMES.scene1.from} durationInFrames={SCENE_FRAMES.scene1.duration}>
        <Scene1CityPollution />
      </Sequence>
      <Sequence from={SCENE_FRAMES.scene2.from} durationInFrames={SCENE_FRAMES.scene2.duration}>
        <Scene2BrowserSearch />
      </Sequence>
      <Sequence from={SCENE_FRAMES.scene3.from} durationInFrames={SCENE_FRAMES.scene3.duration}>
        <Scene3VenusTab />
      </Sequence>
      <Sequence from={SCENE_FRAMES.scene4.from} durationInFrames={SCENE_FRAMES.scene4.duration}>
        <Scene4MarsTab />
      </Sequence>
      <Sequence from={SCENE_FRAMES.scene5.from} durationInFrames={SCENE_FRAMES.scene5.duration}>
        <Scene5SaturnTab />
      </Sequence>
      <Sequence from={SCENE_FRAMES.scene6.from} durationInFrames={SCENE_FRAMES.scene6.duration}>
        <Scene6GreenEnding />
      </Sequence>

      {/* Global Overlays */}
      <KineticBadge />
      <SubtitleOverlay />

      {/* Background Music */}
      <BgmTrack />

      {/* Scene Voice-Over Audio Tracks */}
      <Sequence from={SCENE_FRAMES.scene1.from} durationInFrames={SCENE_FRAMES.scene1.duration} layout="none">
        <Audio src={staticFile("audio/scenes_2d/scene_01_kota_polusi.mp3")} volume={1} />
      </Sequence>
      <Sequence from={SCENE_FRAMES.scene2.from} durationInFrames={SCENE_FRAMES.scene2.duration} layout="none">
        <Audio src={staticFile("audio/scenes_2d/scene_02_browser_search.mp3")} volume={1} />
      </Sequence>
      <Sequence from={SCENE_FRAMES.scene3.from} durationInFrames={SCENE_FRAMES.scene3.duration} layout="none">
        <Audio src={staticFile("audio/scenes_2d/scene_03_venus.mp3")} volume={1} />
      </Sequence>
      <Sequence from={SCENE_FRAMES.scene4.from} durationInFrames={SCENE_FRAMES.scene4.duration} layout="none">
        <Audio src={staticFile("audio/scenes_2d/scene_04_mars.mp3")} volume={1} />
      </Sequence>
      <Sequence from={SCENE_FRAMES.scene5.from} durationInFrames={SCENE_FRAMES.scene5.duration} layout="none">
        <Audio src={staticFile("audio/scenes_2d/scene_05_saturnus.mp3")} volume={1} />
      </Sequence>
      <Sequence from={SCENE_FRAMES.scene6.from} durationInFrames={SCENE_FRAMES.scene6.duration} layout="none">
        <Audio src={staticFile("audio/scenes_2d/scene_06_penutup_bumi.mp3")} volume={1} />
      </Sequence>

      {/* Timed SFX Cues */}
      {SFX_CUES_SEC.map((c, idx) => (
        <Sequence
          key={idx}
          from={Math.round(c.fromSec * FPS)}
          durationInFrames={Math.round(c.durSec * FPS)}
          layout="none"
        >
          <Audio src={staticFile(c.file)} volume={c.volume} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
