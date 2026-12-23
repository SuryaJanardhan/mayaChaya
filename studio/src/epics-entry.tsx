import React from "react";
import { Composition, registerRoot } from "remotion";
import { EpicShortEngine, EpicStoryTiming } from "./epics/EpicShortEngine";
import { EpicSetsPreview } from "./epics/EpicSetsPreview";
import { EpicShelfPreview } from "./epics/EpicShelfPreview";
import epicShort01 from "./epics/stories/epic_short_01.json";

const EpicsRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="EpicShortDynamic"
        component={EpicShortEngine}
        durationInFrames={epicShort01.durationInFrames}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{ story: epicShort01 as unknown as EpicStoryTiming }}
        calculateMetadata={({ props }) => ({
          durationInFrames: props.story.durationInFrames,
          fps: props.story.fps,
        })}
      />
      <Composition
        id="EpicSetsPreview"
        component={EpicSetsPreview}
        durationInFrames={1}
        fps={30}
        width={2160}
        height={1280}
      />
      <Composition
        id="EpicShelfPreview"
        component={EpicShelfPreview}
        durationInFrames={1}
        fps={30}
        width={720}
        height={1280}
      />
    </>
  );
};

registerRoot(EpicsRoot);
