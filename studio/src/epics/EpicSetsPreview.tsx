import React from "react";
import { PalaceArchSet } from "./PalaceSet";
import { MountainSunburstSet, RiverNightSet } from "./EpicSets";
import { EPIC_PUPPETS, PuppetFigure } from "./PuppetFigure";
import { EpicTitleCard, ShortsCaptions } from "./ShortsCaptions";

/**
 * Side-by-side 3-set approval sheet (still frame) showing all 3 approved sets
 * with our locked jointed puppets + bold word-highlighted Shorts captions.
 */
export const EpicSetsPreview: React.FC = () => (
  <div style={{ display: "flex", width: 2160, height: 1280, backgroundColor: "#0a0808" }}>
    {/* Panel 1: Palace Arch Night */}
    <div style={{ position: "relative", width: 720, height: 1280, borderRight: "4px solid #0a0808" }}>
      <PalaceArchSet>
        <PuppetFigure config={EPIC_PUPPETS.divine_blue} x={245} y={886} scale={1.12} facing="right" />
        <PuppetFigure config={EPIC_PUPPETS.guardian_gold} x={475} y={886} scale={1.08} facing="left" />
      </PalaceArchSet>
      <EpicTitleCard title="SET #1" subtitle="Palace Arch Night" top="5%" />
      <ShortsCaptions words={["Even", "death", "stopped", "at", "his", "door."]} activeIndex={1} />
    </div>

    {/* Panel 2: Mountain Sunburst */}
    <div style={{ position: "relative", width: 720, height: 1280, borderRight: "4px solid #0a0808" }}>
      <MountainSunburstSet>
        <PuppetFigure config={EPIC_PUPPETS.prince_tan} x={225} y={886} scale={1.08} facing="right" />
        <PuppetFigure config={EPIC_PUPPETS.divine_blue} x={495} y={886} scale={1.08} facing="left" />
      </MountainSunburstSet>
      <EpicTitleCard title="SET #2" subtitle="Mountain Sunburst" top="5%" />
      <ShortsCaptions words={["Three", "curses", "sealed", "his", "fate."]} activeIndex={2} highlightColor="#ffd966" />
    </div>

    {/* Panel 3: River Night */}
    <div style={{ position: "relative", width: 720, height: 1280 }}>
      <RiverNightSet>
        <PuppetFigure config={EPIC_PUPPETS.guardian_gold} x={235} y={886} scale={1.08} facing="right" />
        <PuppetFigure config={EPIC_PUPPETS.prince_tan} x={485} y={886} scale={1.08} facing="left" />
      </RiverNightSet>
      <EpicTitleCard title="SET #3" subtitle="River Night Ghat" top="5%" />
      <ShortsCaptions words={["One", "ring", "revealed", "a", "thousand", "Ramas."]} activeIndex={2} />
    </div>
  </div>
);
