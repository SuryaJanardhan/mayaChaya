import React from "react";
import { Audio, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { PalaceArchSet } from "./PalaceSet";
import {
  AshokaGardenNightSet,
  BanyanVillageSet,
  BattleChariotFieldSet,
  BattlefieldDuskSet,
  CelestialCosmosSet,
  DeepOceanSurgeSet,
  ForestAshramSet,
  GoldenCitadelSet,
  MountainSunburstSet,
  OceanShoreSet,
  RiverNightSet,
  SnowHimalayaPeakSet,
  TreeGridStageSet,
} from "./EpicSets";
import { EpicProp, EpicPropPlacement } from "./EpicProps";
import { ArmPose, EPIC_PUPPETS, PuppetAction, PuppetFigure, PuppetPreset } from "./PuppetFigure";
import { DivineFrameBorder, DivineProgressBar, EpicTitleCard, ShortsCaptions } from "./ShortsCaptions";
import { computeVfxShake, EpicVfxConfig, EpicVfxLayer } from "./EpicVfx";

export type EpicSetId =
  | "palace_arch_night"
  | "mountain_sunburst"
  | "river_night"
  | "forest_ashram"
  | "battlefield_dusk"
  | "ocean_shore"
  | "golden_citadel"
  | "celestial_cosmos"
  | "banyan_village"
  | "tree_grid_stage"
  | "deep_ocean_surge"
  | "ashoka_garden_night"
  | "snow_himalaya_peak"
  | "battle_chariot_field";

export interface EpicCameraSpec {
  /** Zoom multiplier for this beat (default 1.0, e.g. 1.25 for medium, 1.45 for close-up). */
  zoom?: number;
  /** Focus X origin percentage 0..100 (default 50). */
  originX?: number;
  /** Focus Y origin percentage 0..100 (default 58). */
  originY?: number;
  /** Horizontal drift in px across the beat (default 0). */
  panX?: number;
  /** Vertical drift in px across the beat (default 0). */
  panY?: number;
}

export interface EpicPuppetPlacement {
  preset: PuppetPreset;
  x: number;
  y?: number;
  scale?: number;
  facing?: "left" | "right" | "front";
  leftArm?: ArmPose;
  rightArm?: ArmPose;
  speaking?: boolean;
  avatara?: boolean;
  heartGlow?: boolean;
  action?: PuppetAction;
  /** Optional short label fading softly above the character for ~1.5s on beat entry. */
  nameTag?: string;
}

export interface EpicBeat {
  id: string;
  set: EpicSetId;
  text: string;
  title?: string;
  subtitle?: string;
  /** Optional binge-series badge, e.g. "PART 1/5". */
  partBadge?: string;
  highlightColor?: string;
  auraAtX?: number;
  camera?: EpicCameraSpec;
  vfx?: EpicVfxConfig[];
  props?: EpicPropPlacement[];
  startS: number;
  endS: number;
  startFrame: number;
  spokenEndFrame: number;
  endFrame: number;
  puppets: EpicPuppetPlacement[];
}

export interface EpicStoryTiming {
  title: string;
  subtitle: string;
  fps: number;
  durationS: number;
  durationInFrames: number;
  audioFile: string;
  beats: EpicBeat[];
}

const SetRenderer: React.FC<{ set: EpicSetId; children: React.ReactNode }> = ({ set, children }) => {
  switch (set) {
    case "mountain_sunburst":
      return <MountainSunburstSet>{children}</MountainSunburstSet>;
    case "river_night":
      return <RiverNightSet>{children}</RiverNightSet>;
    case "forest_ashram":
      return <ForestAshramSet>{children}</ForestAshramSet>;
    case "battlefield_dusk":
      return <BattlefieldDuskSet>{children}</BattlefieldDuskSet>;
    case "ocean_shore":
      return <OceanShoreSet>{children}</OceanShoreSet>;
    case "golden_citadel":
      return <GoldenCitadelSet>{children}</GoldenCitadelSet>;
    case "celestial_cosmos":
      return <CelestialCosmosSet>{children}</CelestialCosmosSet>;
    case "banyan_village":
      return <BanyanVillageSet>{children}</BanyanVillageSet>;
    case "tree_grid_stage":
      return <TreeGridStageSet>{children}</TreeGridStageSet>;
    case "deep_ocean_surge":
      return <DeepOceanSurgeSet>{children}</DeepOceanSurgeSet>;
    case "ashoka_garden_night":
      return <AshokaGardenNightSet>{children}</AshokaGardenNightSet>;
    case "snow_himalaya_peak":
      return <SnowHimalayaPeakSet>{children}</SnowHimalayaPeakSet>;
    case "battle_chariot_field":
      return <BattleChariotFieldSet>{children}</BattleChariotFieldSet>;
    case "palace_arch_night":
    default:
      return <PalaceArchSet>{children}</PalaceArchSet>;
  }
};

const CROSSFADE_FRAMES = 42;

const smootherstep = (u: number): number => {
  const c = Math.max(0, Math.min(1, u));
  return c * c * c * (c * (c * 6 - 15) + 10);
};

const lerp = (a: number, b: number, t: number): number => a + (b - a) * t;

const BeatLayer: React.FC<{
  beat: EpicBeat;
  localFrame: number;
  spokenDur: number;
  isSpoken: boolean;
  t: number;
  layerKey: string;
  opacity: number;
}> = ({ beat, localFrame, spokenDur, isSpoken, t, layerKey, opacity }) => (
  <div
    style={{
      position: "absolute",
      inset: 0,
      width: 720,
      height: 1280,
      opacity,
    }}
  >
    <SetRenderer set={beat.set}>
      {/* Soft radial storytelling aura behind focal character (zero hard disc edge) */}
      {typeof beat.auraAtX === "number" ? (
        <>
          <defs>
            <radialGradient id={`ep-aura-${beat.id}-${layerKey}`} cx="50%" cy="50%" r="50%">
              <stop offset="0%" stopColor="#ffe08a" stopOpacity={0.34 + Math.sin(t * 2.4) * 0.06} />
              <stop offset="55%" stopColor="#ffe08a" stopOpacity="0.1" />
              <stop offset="100%" stopColor="#ffe08a" stopOpacity="0" />
            </radialGradient>
          </defs>
          <circle
            cx={beat.auraAtX}
            cy={755}
            r={165 + Math.sin(t * 2.4) * 10}
            fill={`url(#ep-aura-${beat.id}-${layerKey})`}
          />
        </>
      ) : null}

      {beat.props?.map((pr, pi) => (
        <EpicProp key={`prop-${beat.id}-${pi}`} id={pr.id} x={pr.x} y={pr.y} scale={pr.scale} rotation={pr.rotation} t={t} />
      ))}

      {beat.puppets.map((p, i) => {
        const base = EPIC_PUPPETS[p.preset];
        const py = p.y ?? 886;
        const pScale = (p.scale ?? 1.08) * 1.12;
        const tagOpacity = p.nameTag
          ? interpolate(localFrame, [0, 12, 38, 56], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
          : 0;
        return (
          <React.Fragment key={`${beat.id}-${p.preset}-${i}`}>
            <ellipse
              cx={p.x}
              cy={py + 4}
              rx={38 * pScale}
              ry={9 * pScale}
              fill="#0c0706"
              opacity={0.42}
            />
            <PuppetFigure
              config={{
                ...base,
                leftArm: p.leftArm ?? base.leftArm,
                rightArm: p.rightArm ?? base.rightArm,
              }}
              x={p.x}
              y={py}
              scale={pScale}
              t={isSpoken && p.speaking ? t * 1.45 : t}
              facing={p.facing ?? "front"}
              avatara={p.avatara}
              heartGlow={p.heartGlow}
              action={p.action}
              actionProgress={Math.min(1, localFrame / Math.max(1, spokenDur * 0.78))}
            />
            {p.nameTag && tagOpacity > 0.02 ? (() => {
              const pillW = Math.max(104, p.nameTag.length * 10 + 26);
              return (
                <g transform={`translate(${p.x}, ${py - 262 * pScale})`} opacity={tagOpacity}>
                  <rect x={-pillW / 2} y={-15} width={pillW} height={24} rx={12} fill="rgba(14,10,12,0.82)" stroke="#f5d178" strokeWidth="1.2" />
                  <text
                    x={0}
                    y={2}
                    textAnchor="middle"
                    fill="#ffe8a8"
                    fontFamily="'Liberation Serif', Georgia, serif"
                    fontSize={12.5}
                    fontWeight={700}
                    letterSpacing={1.4}
                  >
                    {p.nameTag.toUpperCase()}
                  </text>
                </g>
              );
            })() : null}
          </React.Fragment>
        );
      })}
    </SetRenderer>
    <EpicVfxLayer vfx={beat.vfx} localFrame={localFrame} t={t} />
  </div>
);

/**
 * Reusable JSON-driven Short renderer for Untold Indian Epics.
 * Uses silky cross-dissolves + continuous camera drift so scenes flow like one unbroken film.
 */
export const EpicShortEngine: React.FC<{ story: EpicStoryTiming }> = ({ story }) => {
  const frame = useCurrentFrame();
  const { fps, width } = useVideoConfig();
  const hdScale = width / 720;
  const t = frame / fps;

  const beatIdx = Math.max(
    0,
    story.beats.findIndex((b, i) => frame < b.endFrame || i === story.beats.length - 1),
  );
  const beat = story.beats[beatIdx];
  const prevBeat = beatIdx > 0 ? story.beats[beatIdx - 1] : null;
  const localFrame = Math.max(0, frame - beat.startFrame);
  const spokenDur = Math.max(1, beat.spokenEndFrame - beat.startFrame);
  const isSpoken = frame >= beat.startFrame && frame <= beat.spokenEndFrame;

  const words = beat.text.split(/\s+/).filter(Boolean);
  const activeWordIdx = isSpoken
    ? Math.min(words.length - 1, Math.floor((localFrame / spokenDur) * words.length))
    : -1;

  // Smootherstep cross-dissolve progress (no fade-to-black dip; prevBeat holds underneath)
  const xfade =
    prevBeat !== null
      ? smootherstep((frame - beat.startFrame) / CROSSFADE_FRAMES)
      : 1;

  // Continuous liquid camera glide — smoothly blends from prevBeat's end framing into beat's framing
  // so there is ZERO single-frame zoom/origin/pan snap on scene swaps.
  const beatDur = Math.max(1, beat.endFrame - beat.startFrame);
  const beatEase = smootherstep(localFrame / beatDur);
  const globalZoom = interpolate(frame, [0, story.durationInFrames], [1.0, 1.055], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const globalPanY = Math.sin(t * 0.42) * 3.0;
  const prevZoom = prevBeat?.camera?.zoom ?? 1.0;
  const prevOriginX = prevBeat?.camera?.originX ?? 50;
  const prevOriginY = prevBeat?.camera?.originY ?? 58;
  const prevPanX = prevBeat?.camera?.panX ?? 0;
  const prevPanY = prevBeat?.camera?.panY ?? 0;
  const targetZoom = beat.camera?.zoom ?? 1.0;
  const targetOriginX = beat.camera?.originX ?? 50;
  const targetOriginY = beat.camera?.originY ?? 58;
  const camZoom = prevBeat ? lerp(prevZoom, targetZoom, xfade) : targetZoom;
  const camOriginX = prevBeat ? lerp(prevOriginX, targetOriginX, xfade) : targetOriginX;
  const camOriginY = prevBeat ? lerp(prevOriginY, targetOriginY, xfade) : targetOriginY;
  const camPanX = prevBeat
    ? lerp(prevPanX, (beat.camera?.panX ?? 0) * beatEase, xfade)
    : (beat.camera?.panX ?? 0) * beatEase;
  const camPanY = prevBeat
    ? lerp(prevPanY, (beat.camera?.panY ?? 0) * beatEase, xfade)
    : (beat.camera?.panY ?? 0) * beatEase;
  const shake = computeVfxShake(beat.vfx, localFrame, t);

  const masterFade = interpolate(
    frame,
    [0, 18, story.durationInFrames - 32, story.durationInFrames - 1],
    [0, 1, 1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
  );

  // Silky fade-in & fade-out for opening title card
  const titleOpacity = beat.title
    ? interpolate(
        localFrame,
        [0, 20, Math.max(40, beat.endFrame - beat.startFrame - 24), Math.max(45, beat.endFrame - beat.startFrame)],
        [0, 1, 1, 0],
        { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
      )
    : 0;

  return (
    <div style={{ position: "relative", width, height: (1280 * width) / 720, backgroundColor: "#0e0808", overflow: "hidden" }}>
    <div style={{ position: "relative", width: 720, height: 1280, transform: `scale(${hdScale})`, transformOrigin: "top left", backgroundColor: "#0e0808", opacity: masterFade }}>
      <Audio src={staticFile(story.audioFile)} />

      {/* Continuous camera container */}
      <div
        style={{
          position: "relative",
          width: 720,
          height: 1280,
          transform: `translate(${(camPanX + shake.x).toFixed(2)}px, ${(globalPanY + camPanY + shake.y).toFixed(2)}px) scale(${(globalZoom * camZoom).toFixed(4)})`,
          transformOrigin: `${camOriginX}% ${camOriginY}%`,
        }}
      >
        {prevBeat && xfade < 1 ? (
          <BeatLayer
            beat={prevBeat}
            localFrame={Math.max(0, frame - prevBeat.startFrame)}
            spokenDur={Math.max(1, prevBeat.spokenEndFrame - prevBeat.startFrame)}
            isSpoken={false}
            t={t}
            layerKey="prev"
            opacity={1}
          />
        ) : null}

        <BeatLayer
          beat={beat}
          localFrame={localFrame}
          spokenDur={spokenDur}
          isSpoken={isSpoken}
          t={t}
          layerKey="curr"
          opacity={xfade}
        />
      </div>

      {/* Continuous floating golden dust motes above transitions (zero flicker across beats) */}
      <svg
        width={720}
        height={1280}
        viewBox="0 0 720 1280"
        style={{ position: "absolute", inset: 0, pointerEvents: "none" }}
      >
        {Array.from({ length: 20 }).map((_, mi) => {
          const mx = ((mi * 97 + t * (9 + (mi % 4) * 3.5)) % 720);
          const my = 120 + ((mi * 131 - t * (5.5 + (mi % 3) * 2.5) + 1200) % 860);
          const mr = 1.2 + (mi % 3) * 0.7;
          return (
            <circle
              key={`mote-${mi}`}
              cx={mx}
              cy={my}
              r={mr}
              fill="#ffe8a8"
              opacity={0.18 + 0.16 * Math.sin(t * 2.0 + mi)}
            />
          );
        })}
      </svg>

      {/* Soft top & bottom legibility scrims for title & subtitle readability */}
      <div
        style={{
          position: "absolute",
          top: 0,
          left: 0,
          right: 0,
          height: 230,
          background: "linear-gradient(180deg, rgba(10,6,8,0.68) 0%, rgba(10,6,8,0.22) 58%, rgba(10,6,8,0) 100%)",
          pointerEvents: "none",
        }}
      />
      <div
        style={{
          position: "absolute",
          bottom: 0,
          left: 0,
          right: 0,
          height: 360,
          background: "linear-gradient(0deg, rgba(8,5,6,0.72) 0%, rgba(8,5,6,0.28) 62%, rgba(8,5,6,0) 100%)",
          pointerEvents: "none",
        }}
      />

      {beat.title ? (
        <div style={{ opacity: titleOpacity }}>
          <EpicTitleCard title={beat.title} subtitle={beat.subtitle} top="4.8%" />
        </div>
      ) : null}

      {beat.partBadge ? (
        <div
          style={{
            position: "absolute",
            top: beat.title ? "15.2%" : "5.2%",
            left: 0,
            right: 0,
            display: "flex",
            justifyContent: "center",
            pointerEvents: "none",
          }}
        >
          <div
            style={{
              padding: "5px 16px",
              borderRadius: 999,
              background: "rgba(18, 12, 10, 0.76)",
              border: "1px solid rgba(248, 214, 128, 0.7)",
              color: "#ffe48f",
              fontFamily: "'Liberation Serif', Georgia, serif",
              fontSize: 16,
              fontWeight: 700,
              letterSpacing: "0.14em",
            }}
          >
            {beat.partBadge.toUpperCase()}
          </div>
        </div>
      ) : null}

      <DivineFrameBorder />

      <DivineProgressBar progress={frame / Math.max(1, story.durationInFrames - 1)} />

      <ShortsCaptions
        words={words}
        activeIndex={activeWordIdx}
        highlightColor="#f7d982"
        top="77%"
      />
    </div>
    </div>
  );
};
