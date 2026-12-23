import { WhenTheWheelSank } from "./WhenTheWheelSank";
import { SongInTheRain } from "./SongInTheRain";
import { KurukshetraActed } from "./KurukshetraActed";
import { Kurukshetra } from "./Kurukshetra";
import { LastClothespin } from "./LastClothespin";
import { RedPatang } from "./RedPatang";
import { KarnaWheel } from "./KarnaWheel";
import { KarnaWheelDrama } from "./KarnaWheelDrama";
import { KarnaKrishnaDrama } from "./KarnaKrishnaDrama";
import { ThreeGlowingDharma } from "./ThreeGlowingDharma";
import { CompareThreeRig } from "./CompareThreeRig";
import { CompareHybrid2D3D } from "./CompareHybrid2D3D";
import { PersistentWorld3Shots } from "./PersistentWorld3Shots";
import { ChakravyuhaBreakdown } from "./ChakravyuhaBreakdown";
import { ConceptEngine } from "./engine/ConceptEngine";
import { ConceptSpec } from "./engine/types";
import zipperSpec from "./data/concepts/zipper.json";
import hydroDamSpec from "./data/concepts/hydro_dam.json";
import rocketStagingSpec from "./data/concepts/rocket_staging.json";
import gravityAssistSpec from "./data/concepts/gravity_assist.json";
import voyagerGravityAssistSpec from "./data/concepts/voyager_gravity_assist.json";
import { AnnapurnaProof } from "./diorama2d/AnnapurnaProof";
import annapurnaTiming from "./data/annapurna_proof_timing.json";
import { GitaFinalHouse, GITA_FINAL_HOUSE_CONFIG } from "./diorama2d/GitaFinalHouse";
import { GlobalTemplateDemo, GLOBAL_TEMPLATE_DEMO_FRAMES } from "./template/GlobalTemplateDemo";
import { GitaEnsembleV4, GITA_ENSEMBLE_V4_FRAMES } from "./diorama2d/GitaEnsembleV4";
import { EpicShelfPreview } from "./epics/EpicShelfPreview";
import { EpicSetsPreview } from "./epics/EpicSetsPreview";
import { EpicShortEngine, EpicStoryTiming } from "./epics/EpicShortEngine";
import epicShort01 from "./epics/stories/epic_short_01.json";
import epicShort02 from "./epics/stories/epic-short-02.json";
import epicShort03 from "./epics/stories/epic-short-03.json";
import epicShort04 from "./epics/stories/epic-short-04.json";
import epicShort05 from "./epics/stories/epic-short-05.json";
import epicShort06 from "./epics/stories/epic-short-06.json";
import epicShort07 from "./epics/stories/epic-short-07.json";
import epicShort07V2 from "./epics/stories/epic-short-07-v2.json";
import epicShort0760s from "./epics/stories/epic-short-07-60s.json";
import epicShort0760sV2 from "./epics/stories/epic-short-07-60s-v2.json";
import epicShort08 from "./epics/stories/epic-short-08-rama-hanuman-60s.json";
import React from "react";
import { Composition } from "remotion";
import { ArjunaProofProps, ArjunaTwilightProof } from "./ArjunaTwilightProof";
import {
  ArjunaDioramaProof,
  ArjunaDioramaProps,
} from "./ArjunaDioramaProof";
import { MahabharataBirdTest } from "./MahabharataBirdTest";
import { ArjunaRichDiorama } from "./ArjunaRichDiorama";
import { ArjunaBlenderComposite } from "./ArjunaBlenderComposite";

const defaultProps: ArjunaProofProps = {
  title: "ARJUNA",
  subtitle: "THE GANDIVA VOW",
  caption: "My aim is dharma alone.",
  cueFrame: 72,
};

const dioramaDefaultProps: ArjunaDioramaProps = {
  hookTitle: "THE UNBLINKING AIM",
  captionWords: [
    "One",
    "breath.",
    "One",
    "unblinking",
    "aim.",
    "Dharma",
    "flies.",
  ],
  cueFrame: 72,
};

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition id="KurukshetraActed" component={KurukshetraActed} durationInFrames={300} fps={30} width={720} height={1280}/>
      <Composition id="KrishnaAwakensArjuna" component={Kurukshetra} durationInFrames={300} fps={30} width={720} height={1280}/>
      <Composition id="LastClothespin" component={LastClothespin} durationInFrames={240} fps={30} width={720} height={1280}/>
      <Composition id="RedPatang" component={RedPatang} durationInFrames={300} fps={30} width={720} height={1280}/>
      <Composition id="KarnaWheel" component={KarnaWheel} durationInFrames={300} fps={30} width={720} height={1280}/>
      <Composition id="KarnaWheelDrama" component={KarnaWheelDrama} durationInFrames={390} fps={30} width={720} height={1280}/>
      <Composition id="KarnaKrishnaDrama" component={KarnaKrishnaDrama} durationInFrames={630} fps={30} width={720} height={1280}/>
      <Composition id="ThreeGlowingDharma" component={ThreeGlowingDharma} durationInFrames={450} fps={30} width={720} height={1280}/>
      <Composition id="CompareThreeRig" component={CompareThreeRig} durationInFrames={150} fps={30} width={720} height={1280}/>
      <Composition id="CompareHybrid2D3D" component={CompareHybrid2D3D} durationInFrames={150} fps={30} width={720} height={1280}/>
      <Composition id="PersistentWorld3Shots" component={PersistentWorld3Shots} durationInFrames={270} fps={30} width={720} height={1280}/>
      <Composition id="ChakravyuhaBreakdown" component={ChakravyuhaBreakdown} durationInFrames={900} fps={30} width={720} height={1280}/>
      <Composition id="WhenTheWheelSank" component={WhenTheWheelSank} durationInFrames={1800} fps={30} width={720} height={1280}/>
      <Composition id="SongInTheRain" component={SongInTheRain} durationInFrames={1800} fps={30} width={720} height={1280}/>
      <Composition
        id="ConceptZipper"
        component={() => <ConceptEngine spec={zipperSpec as unknown as ConceptSpec} />}
        durationInFrames={zipperSpec.durationInFrames}
        fps={zipperSpec.fps}
        width={zipperSpec.width}
        height={zipperSpec.height}
      />
      <Composition
        id="ConceptHydroDam"
        component={() => <ConceptEngine spec={hydroDamSpec as unknown as ConceptSpec} />}
        durationInFrames={hydroDamSpec.durationInFrames}
        fps={hydroDamSpec.fps}
        width={hydroDamSpec.width}
        height={hydroDamSpec.height}
      />
      <Composition
        id="ConceptRocketStaging"
        component={() => <ConceptEngine spec={rocketStagingSpec as unknown as ConceptSpec} />}
        durationInFrames={rocketStagingSpec.durationInFrames}
        fps={rocketStagingSpec.fps}
        width={rocketStagingSpec.width}
        height={rocketStagingSpec.height}
      />
      <Composition
        id="ConceptGravityAssist"
        component={() => <ConceptEngine spec={gravityAssistSpec as unknown as ConceptSpec} />}
        durationInFrames={gravityAssistSpec.durationInFrames}
        fps={gravityAssistSpec.fps}
        width={gravityAssistSpec.width}
        height={gravityAssistSpec.height}
      />
      <Composition
        id="VoyagerGravityAssist"
        component={() => <ConceptEngine spec={voyagerGravityAssistSpec as unknown as ConceptSpec} />}
        durationInFrames={voyagerGravityAssistSpec.durationInFrames}
        fps={voyagerGravityAssistSpec.fps}
        width={voyagerGravityAssistSpec.width}
        height={voyagerGravityAssistSpec.height}
      />
      <Composition
        id="EpicShort04"
        component={() => <EpicShortEngine story={epicShort04 as unknown as EpicStoryTiming} />}
        durationInFrames={epicShort04.durationInFrames}
        fps={epicShort04.fps}
        width={1080}
        height={1920}
      />
      <Composition
        id="EpicShort05"
        component={() => <EpicShortEngine story={epicShort05 as unknown as EpicStoryTiming} />}
        durationInFrames={epicShort05.durationInFrames}
        fps={epicShort05.fps}
        width={1080}
        height={1920}
      />
      <Composition
        id="EpicShort06"
        component={() => <EpicShortEngine story={epicShort06 as unknown as EpicStoryTiming} />}
        durationInFrames={epicShort06.durationInFrames}
        fps={epicShort06.fps}
        width={1080}
        height={1920}
      />
      <Composition
        id="EpicShort07"
        component={() => <EpicShortEngine story={epicShort07 as unknown as EpicStoryTiming} />}
        durationInFrames={epicShort07.durationInFrames}
        fps={epicShort07.fps}
        width={1080}
        height={1920}
      />
      <Composition
        id="EpicShort07V2"
        component={() => <EpicShortEngine story={epicShort07V2 as unknown as EpicStoryTiming} />}
        durationInFrames={epicShort07V2.durationInFrames}
        fps={epicShort07V2.fps}
        width={1080}
        height={1920}
      />
      <Composition
        id="EpicShort0760s"
        component={() => <EpicShortEngine story={epicShort0760s as unknown as EpicStoryTiming} />}
        durationInFrames={epicShort0760s.durationInFrames}
        fps={epicShort0760s.fps}
        width={1080}
        height={1920}
      />
      <Composition
        id="EpicShort0760sV2"
        component={() => <EpicShortEngine story={epicShort0760sV2 as unknown as EpicStoryTiming} />}
        durationInFrames={epicShort0760sV2.durationInFrames}
        fps={epicShort0760sV2.fps}
        width={1080}
        height={1920}
      />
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
        id="EpicShort08RamaHanuman60s"
        component={() => <EpicShortEngine story={epicShort08 as unknown as EpicStoryTiming} />}
        durationInFrames={epicShort08.durationInFrames}
        fps={epicShort08.fps}
        width={1080}
        height={1920}
      />
      <Composition
        id="EpicShort02"
        component={() => <EpicShortEngine story={epicShort02 as unknown as EpicStoryTiming} />}
        durationInFrames={epicShort02.durationInFrames}
        fps={epicShort02.fps}
        width={720}
        height={1280}
      />
      <Composition
        id="EpicShort03"
        component={() => <EpicShortEngine story={epicShort03 as unknown as EpicStoryTiming} />}
        durationInFrames={epicShort03.durationInFrames}
        fps={epicShort03.fps}
        width={720}
        height={1280}
      />
      <Composition
        id="EpicShort01"
        component={() => <EpicShortEngine story={epicShort01 as unknown as EpicStoryTiming} />}
        durationInFrames={epicShort01.durationInFrames}
        fps={epicShort01.fps}
        width={720}
        height={1280}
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
      <Composition
        id="GitaEnsembleV4"
        component={GitaEnsembleV4}
        durationInFrames={GITA_ENSEMBLE_V4_FRAMES}
        fps={30}
        width={720}
        height={1280}
      />
      <Composition
        id="GlobalTemplateDemo"
        component={GlobalTemplateDemo}
        durationInFrames={GLOBAL_TEMPLATE_DEMO_FRAMES}
        fps={30}
        width={720}
        height={1280}
      />
      <Composition
        id="AnnapurnaProof"
        component={AnnapurnaProof}
        durationInFrames={annapurnaTiming.durationInFrames}
        fps={annapurnaTiming.fps}
        width={720}
        height={1280}
      />
      <Composition
        id={GITA_FINAL_HOUSE_CONFIG.id}
        component={GitaFinalHouse}
        durationInFrames={GITA_FINAL_HOUSE_CONFIG.durationInFrames}
        fps={GITA_FINAL_HOUSE_CONFIG.fps}
        width={GITA_FINAL_HOUSE_CONFIG.width}
        height={GITA_FINAL_HOUSE_CONFIG.height}
      />
      <Composition
        id="ArjunaTwilightProof"
        component={ArjunaTwilightProof}
        durationInFrames={120}
        fps={24}
        width={720}
        height={1280}
        defaultProps={defaultProps}
      />
      <Composition
        id="ArjunaDioramaProof"
        component={ArjunaDioramaProof}
        durationInFrames={120}
        fps={24}
        width={720}
        height={1280}
        defaultProps={dioramaDefaultProps}
      />
      <Composition
        id="MahabharataBirdTest"
        component={MahabharataBirdTest}
        durationInFrames={1520}
        fps={24}
        width={720}
        height={1280}
      />
      <Composition
        id="ArjunaRichDiorama"
        component={ArjunaRichDiorama}
        durationInFrames={490}
        fps={30}
        width={720}
        height={1280}
      />
      <Composition
        id="ArjunaBlenderComposite"
        component={ArjunaBlenderComposite}
        durationInFrames={120}
        fps={24}
        width={720}
        height={1280}
      />
    </>
  );
};
