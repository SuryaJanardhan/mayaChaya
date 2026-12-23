import React from "react";
import { EPIC_PUPPETS, PuppetFigure } from "./PuppetFigure";
import { PalaceArchSet } from "./PalaceSet";

/**
 * Generalized Asset Shelf v2 (still frame): all 6 distinct reusable paper-puppets
 * clearly separating divine_blue (plume/guide) vs royal_blue_archer (no plume/bow)
 * and featuring the dedicated feminine woman_grace (saree/blouse/jhumkas/lashes) rig.
 */
export const EpicShelfPreview: React.FC = () => (
  <div style={{ position: "relative", width: 720, height: 1280 }}>
    <PalaceArchSet>
      {/* Top row: Krishna vs Rama vs Feminine Saree Rig */}
      <PuppetFigure config={EPIC_PUPPETS.divine_blue} x={175} y={640} scale={0.94} facing="right" />
      <PuppetFigure config={EPIC_PUPPETS.royal_blue_archer} x={360} y={640} scale={0.94} facing="front" />
      <PuppetFigure config={EPIC_PUPPETS.woman_grace} x={545} y={640} scale={0.92} facing="left" />

      {/* Bottom row: Lakshmana vs Hanuman/Guardian vs Elder Sage */}
      <PuppetFigure config={EPIC_PUPPETS.lakshmana_guard} x={175} y={915} scale={0.92} facing="right" />
      <PuppetFigure config={EPIC_PUPPETS.guardian_gold} x={360} y={915} scale={0.90} facing="front" />
      <PuppetFigure config={EPIC_PUPPETS.sage_elder} x={545} y={915} scale={0.92} facing="left" />

      {[
        { x: 175, y: 670, label: "DIVINE GUIDE (PLUME)" },
        { x: 360, y: 670, label: "BLUE ARCHER (NO PLUME)" },
        { x: 545, y: 670, label: "WOMAN GRACE (SAREE)" },
        { x: 175, y: 948, label: "TEAL GUARD ARCHER" },
        { x: 360, y: 948, label: "GOLDEN GUARDIAN" },
        { x: 545, y: 948, label: "ELDER SAGE" },
      ].map((item) => (
        <text
          key={item.label}
          x={item.x}
          y={item.y}
          textAnchor="middle"
          fill="#f2dfb4"
          fontFamily="'Liberation Serif', Georgia, serif"
          fontSize="11.5"
          fontWeight="600"
          letterSpacing="1.1"
        >
          {item.label}
        </text>
      ))}

      <text
        x="360"
        y="1040"
        textAnchor="middle"
        fill="#f7e7c0"
        fontFamily="'Liberation Serif', Georgia, serif"
        fontSize="24"
        fontWeight="700"
        letterSpacing="3"
      >
        GENERALIZED ASSET SHELF v2
      </text>
      <text
        x="360"
        y="1074"
        textAnchor="middle"
        fill="#d6b984"
        fontFamily="'Inter', system-ui, sans-serif"
        fontSize="14.5"
        letterSpacing="1.1"
      >
        6 distinct reusable rigs · zero Krishna/Rama conflation · feminine saree silhouette
      </text>
    </PalaceArchSet>
  </div>
);
