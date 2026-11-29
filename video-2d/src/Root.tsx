import React from "react";
import { Composition, Folder } from "remotion";
import { FPS, SCENE_FRAMES, TOTAL_FRAMES } from "./data/timeline";
import { MainVideo } from "./MainVideo";
import { Scene1CityPollution } from "./scenes/Scene1CityPollution";
import { Scene2BrowserSearch } from "./scenes/Scene2BrowserSearch";
import { Scene3VenusTab } from "./scenes/Scene3VenusTab";
import { Scene4MarsTab } from "./scenes/Scene4MarsTab";
import { Scene5SaturnTab } from "./scenes/Scene5SaturnTab";
import { Scene6GreenEnding } from "./scenes/Scene6GreenEnding";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="KenapaCumaBumi"
        component={MainVideo}
        durationInFrames={TOTAL_FRAMES}
        fps={60}
        width={1920}
        height={1080}
      />

      <Folder name="Scenes">
        <Composition
          id="Scene1-KotaPolusi"
          component={Scene1CityPollution}
          durationInFrames={SCENE_FRAMES.scene1.duration}
          fps={FPS}
          width={1920}
          height={1080}
        />
        <Composition
          id="Scene2-BrowserSearch"
          component={Scene2BrowserSearch}
          durationInFrames={SCENE_FRAMES.scene2.duration}
          fps={FPS}
          width={1920}
          height={1080}
        />
        <Composition
          id="Scene3-Venus"
          component={Scene3VenusTab}
          durationInFrames={SCENE_FRAMES.scene3.duration}
          fps={FPS}
          width={1920}
          height={1080}
        />
        <Composition
          id="Scene4-Mars"
          component={Scene4MarsTab}
          durationInFrames={SCENE_FRAMES.scene4.duration}
          fps={FPS}
          width={1920}
          height={1080}
        />
        <Composition
          id="Scene5-Saturnus"
          component={Scene5SaturnTab}
          durationInFrames={SCENE_FRAMES.scene5.duration}
          fps={FPS}
          width={1920}
          height={1080}
        />
        <Composition
          id="Scene6-PenutupBumi"
          component={Scene6GreenEnding}
          durationInFrames={SCENE_FRAMES.scene6.duration}
          fps={FPS}
          width={1920}
          height={1080}
        />
      </Folder>
    </>
  );
};
