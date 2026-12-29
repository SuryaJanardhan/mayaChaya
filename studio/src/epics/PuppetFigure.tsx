import React from "react";

export type PuppetPreset =
  | "divine_blue"
  | "royal_blue_archer"
  | "guardian_gold"
  | "prince_tan"
  | "sage_elder"
  | "woman_grace"
  | "lakshmana_guard"
  | "sita_grace" // alias kept for backwards compatibility -> feminine rig
  | "ascetic_ash"
  | "warrior_dark_bronze"
  | "fierce_goddess"
  | "child_devotee"
  | "winged_messenger"
  | "elder_queen";
export type ArmPose = "rest" | "speak" | "hold_staff" | "hold_bow" | "namaste";
export type PuppetAction =
  | "idle"
  | "lower_bow"
  | "raise_bow"
  | "bow_deep"
  | "tremble_grief"
  | "avatara_rise"
  | "walk_right"
  | "walk_left";

export interface PuppetConfig {
  id: PuppetPreset;
  label: string;
  skin: string;
  skinDark: string;
  dhoti: string;
  dhotiFold: string;
  sash?: string;
  crown: string;
  jewel: string;
  hair: string;
  leftArm: ArmPose;
  rightArm: ArmPose;
  blouse?: string;
  hasStaff?: boolean;
  hasBow?: boolean;
  hasQuiver?: boolean;
  hasTail?: boolean;
  hasPlume?: boolean;
  isFemale?: boolean;
}

export const EPIC_PUPPETS: Record<PuppetPreset, PuppetConfig> = {
  divine_blue: {
    id: "divine_blue",
    label: "DIVINE GUIDE (FLUTE/PLUME)",
    skin: "#5a92c4",
    skinDark: "#3e6e9a",
    dhoti: "#e3b33a",
    dhotiFold: "#9e3026",
    crown: "#e8b946",
    jewel: "#b52f28",
    hair: "#1b1d28",
    leftArm: "rest",
    rightArm: "speak",
    hasPlume: true,
  },
  royal_blue_archer: {
    id: "royal_blue_archer",
    label: "NOBLE BLUE ARCHER (NO PLUME)",
    skin: "#6297c7",
    skinDark: "#3f6f99",
    dhoti: "#e0ad38",
    dhotiFold: "#a62f26",
    sash: "#d94f38",
    crown: "#e8b946",
    jewel: "#b52f28",
    hair: "#1b1d28",
    leftArm: "rest",
    rightArm: "hold_bow",
    hasBow: true,
    hasQuiver: true,
    hasPlume: false,
  },
  guardian_gold: {
    id: "guardian_gold",
    label: "GUARDIAN",
    skin: "#d8a872",
    skinDark: "#b3804e",
    dhoti: "#b8352a",
    dhotiFold: "#7d2018",
    crown: "#e8b946",
    jewel: "#8f241f",
    hair: "#593822",
    leftArm: "hold_staff",
    rightArm: "rest",
    hasStaff: true,
    hasTail: true,
  },
  prince_tan: {
    id: "prince_tan",
    label: "ROYAL ARCHER",
    skin: "#c98b5b",
    skinDark: "#9e663d",
    dhoti: "#8f3229",
    dhotiFold: "#c89634",
    sash: "#d9aa42",
    crown: "#e8b946",
    jewel: "#9c2f2c",
    hair: "#1f181c",
    leftArm: "rest",
    rightArm: "hold_bow",
    hasBow: true,
    hasQuiver: true,
  },
  sage_elder: {
    id: "sage_elder",
    label: "ROYAL SAGE",
    skin: "#d1a178",
    skinDark: "#a87952",
    dhoti: "#d97a2e",
    dhotiFold: "#9e491c",
    sash: "#f0e2c6",
    crown: "#e8b946",
    jewel: "#8f241f",
    hair: "#d8d6d2",
    leftArm: "hold_staff",
    rightArm: "speak",
    hasStaff: true,
  },
  woman_grace: {
    id: "woman_grace",
    label: "NOBLE WOMAN (SAREE)",
    skin: "#e8ba92",
    skinDark: "#c08d64",
    dhoti: "#b02634",
    dhotiFold: "#e8b946",
    sash: "#f4c860",
    blouse: "#991e2a",
    crown: "#ecc054",
    jewel: "#b52f28",
    hair: "#1a1416",
    leftArm: "namaste",
    rightArm: "namaste",
    isFemale: true,
  },
  sita_grace: {
    id: "sita_grace",
    label: "NOBLE WOMAN (SAREE)",
    skin: "#e8ba92",
    skinDark: "#c08d64",
    dhoti: "#b02634",
    dhotiFold: "#e8b946",
    sash: "#f4c860",
    blouse: "#991e2a",
    crown: "#ecc054",
    jewel: "#b52f28",
    hair: "#1a1416",
    leftArm: "namaste",
    rightArm: "namaste",
    isFemale: true,
  },
  lakshmana_guard: {
    id: "lakshmana_guard",
    label: "LAKSHMANA",
    skin: "#d69c6a",
    skinDark: "#a87042",
    dhoti: "#2c5f5d",
    dhotiFold: "#e3b33a",
    sash: "#c89634",
    crown: "#e8b946",
    jewel: "#8f241f",
    hair: "#1f181c",
    leftArm: "rest",
    rightArm: "hold_bow",
    hasBow: true,
    hasQuiver: true,
  },
  ascetic_ash: {
    id: "ascetic_ash",
    label: "ASCETIC HERMIT",
    skin: "#b8c3cc",
    skinDark: "#8f9ca8",
    dhoti: "#8f5f2e",
    dhotiFold: "#3d2614",
    sash: "#6f4421",
    crown: "#d8d8d0",
    jewel: "#dce8f4",
    hair: "#2d2a30",
    leftArm: "hold_staff",
    rightArm: "speak",
    hasStaff: true,
  },
  warrior_dark_bronze: {
    id: "warrior_dark_bronze",
    label: "BRONZE WARRIOR",
    skin: "#a8724c",
    skinDark: "#7d4f32",
    dhoti: "#6e1c24",
    dhotiFold: "#d99f36",
    sash: "#b5282c",
    crown: "#e8b946",
    jewel: "#d93636",
    hair: "#1c1518",
    leftArm: "rest",
    rightArm: "hold_staff",
    hasStaff: true,
  },
  fierce_goddess: {
    id: "fierce_goddess",
    label: "RADIANT GODDESS",
    skin: "#e6b889",
    skinDark: "#bd8d60",
    dhoti: "#9e1c28",
    dhotiFold: "#f2c85c",
    sash: "#ffd96a",
    blouse: "#7d1420",
    crown: "#f2c85c",
    jewel: "#c92a2a",
    hair: "#161214",
    leftArm: "speak",
    rightArm: "namaste",
    isFemale: true,
  },
  child_devotee: {
    id: "child_devotee",
    label: "YOUNG DEVOTEE",
    skin: "#dca474",
    skinDark: "#b57d50",
    dhoti: "#f0a032",
    dhotiFold: "#c45c1c",
    sash: "#ffe08c",
    crown: "#ecc054",
    jewel: "#b52f28",
    hair: "#22191c",
    leftArm: "rest",
    rightArm: "namaste",
  },
  winged_messenger: {
    id: "winged_messenger",
    label: "WINGED GUARDIAN",
    skin: "#d89c54",
    skinDark: "#a87234",
    dhoti: "#a63a24",
    dhotiFold: "#e8b946",
    sash: "#f5c85b",
    crown: "#f2c85c",
    jewel: "#b52f28",
    hair: "#5c341a",
    leftArm: "speak",
    rightArm: "rest",
    hasTail: true,
  },
  elder_queen: {
    id: "elder_queen",
    label: "ELDER MATRIARCH",
    skin: "#d8ae88",
    skinDark: "#b0825e",
    dhoti: "#7d4f62",
    dhotiFold: "#d9b066",
    sash: "#e8d8b8",
    blouse: "#61384a",
    crown: "#d9b066",
    jewel: "#9e2f2c",
    hair: "#c8c6c2",
    leftArm: "namaste",
    rightArm: "namaste",
    isFemale: true,
  },
};

const INK = "#1a1414";
const SW = 1.9;

/** Jointed 2-segment arm with authentic Kathputli pin circles at shoulder & elbow. */
const JointedArm: React.FC<{
  side: "left" | "right";
  pose: ArmPose;
  skin: string;
  gold: string;
  t?: number;
  slim?: boolean;
}> = ({ side, pose, skin, gold, t = 0, slim = false }) => {
  const s = side === "left" ? -1 : 1;
  const sx = s * (slim ? 22 : 31);
  const sy = slim ? -115 : -112;
  const wave = Math.sin(t * 2.2) * 3;
  const upperW = slim ? 11.5 : 16;
  const upperFillW = slim ? 8.4 : 12.2;
  const foreW = slim ? 10 : 14;
  const foreFillW = slim ? 7.1 : 10.2;

  // Compute elbow & wrist relative to torso center
  let ex = s * (slim ? 32 : 40);
  let ey = slim ? -82 : -74;
  let wx = s * (slim ? 30 : 38);
  let wy = slim ? -50 : -38;

  if (pose === "speak") {
    ex = s * (slim ? 39 : 48);
    ey = -84;
    wx = s * (slim ? 52 : 64);
    wy = -110 + wave;
  } else if (pose === "hold_staff") {
    ex = s * 46;
    ey = -76;
    wx = s * 56;
    wy = -86;
  } else if (pose === "hold_bow") {
    ex = s * 50;
    ey = -78;
    wx = s * 66;
    wy = -92;
  } else if (pose === "namaste") {
    ex = s * (slim ? 30 : 38);
    ey = -80;
    wx = s * 6;
    wy = -98;
  }

  return (
    <g>
      {/* Upper arm */}
      <line x1={sx} y1={sy} x2={ex} y2={ey} stroke={INK} strokeWidth={upperW} strokeLinecap="round" />
      <line x1={sx} y1={sy} x2={ex} y2={ey} stroke={skin} strokeWidth={upperFillW} strokeLinecap="round" />
      {/* Armband */}
      <circle cx={(sx + ex) / 2} cy={(sy + ey) / 2} r={slim ? 4.2 : 5.5} fill={gold} stroke={INK} strokeWidth={1.3} />
      {/* Forearm */}
      <line x1={ex} y1={ey} x2={wx} y2={wy} stroke={INK} strokeWidth={foreW} strokeLinecap="round" />
      <line x1={ex} y1={ey} x2={wx} y2={wy} stroke={skin} strokeWidth={foreFillW} strokeLinecap="round" />
      {/* Wrist bangle */}
      <circle cx={wx} cy={wy} r={slim ? 4.4 : 5.5} fill={skin} stroke={INK} strokeWidth={1.5} />
      <circle cx={wx - (wx - ex) * 0.14} cy={wy - (wy - ey) * 0.14} r={slim ? 3.0 : 3.8} fill={gold} stroke={INK} strokeWidth={1.2} />
      {/* Kathputli joint pin circles */}
      <circle cx={sx} cy={sy} r={3.2} fill={INK} opacity={0.32} />
      <circle cx={sx} cy={sy} r={1.6} fill={gold} />
      <circle cx={ex} cy={ey} r={3.0} fill={INK} opacity={0.3} />
      <circle cx={ex} cy={ey} r={1.5} fill={gold} />
    </g>
  );
};

/**
 * Cosmic Avatar (Vishwarupa) halo, rotating sunburst rays, lotus rings,
 * and symmetrical upper divine arms holding a Chakra & Shankha.
 * Rendered behind the main puppet torso in the exact same Kathputli ink style.
 */
const CosmicAvatarAura: React.FC<{ skin: string; gold: string; t: number; reveal?: number }> = ({
  skin,
  gold,
  t,
  reveal = 1,
}) => {
  const pulse = 1 + Math.sin(t * 2.1) * 0.035;
  const spinSlow = t * 5.5;
  const uid = "avatara-grad";

  return (
    <g opacity={Math.min(1, reveal * 1.15)} transform={`scale(${0.65 + 0.35 * reveal})`}>
      <defs>
        <radialGradient id={uid} cx="50%" cy="50%" r="50%">
          <stop offset="0%" stopColor="#fff3c4" stopOpacity="0.58" />
          <stop offset="32%" stopColor="#f7d982" stopOpacity="0.32" />
          <stop offset="68%" stopColor="#e8a93c" stopOpacity="0.12" />
          <stop offset="100%" stopColor="#e8a93c" stopOpacity="0" />
        </radialGradient>
      </defs>

      {/* Massive cosmic glow centered behind torso & crown */}
      <circle cx="0" cy="-148" r={215 * pulse} fill={`url(#${uid})`} />

      {/* Slowly rotating 18-ray divine sunburst */}
      <g transform={`translate(0, -162) rotate(${spinSlow})`}>
        {Array.from({ length: 18 }).map((_, i) => {
          const angle = i * 20;
          const isMajor = i % 2 === 0;
          const rInner = isMajor ? 58 : 66;
          const rOuter = isMajor ? 168 : 132;
          return (
            <line
              key={`ray-${i}`}
              x1="0"
              y1={-rInner}
              x2="0"
              y2={-rOuter}
              stroke="#fae29a"
              strokeWidth={isMajor ? 2.4 : 1.2}
              strokeLinecap="round"
              opacity={isMajor ? 0.52 : 0.28}
              transform={`rotate(${angle})`}
            />
          );
        })}
      </g>

      {/* Sacred concentric mandala rings with lotus-diamond points */}
      <g transform="translate(0, -162)">
        <circle cx="0" cy="0" r="118" fill="none" stroke="#f7d982" strokeWidth="1.2" opacity="0.42" />
        <circle cx="0" cy="0" r="98" fill="none" stroke="#f7d982" strokeWidth="2.0" strokeDasharray="5 7" opacity="0.5" />
        <circle cx="0" cy="0" r="68" fill="#ffe494" opacity="0.16" />
        {Array.from({ length: 8 }).map((_, i) => (
          <g key={`lotus-${i}`} transform={`rotate(${i * 45}) translate(0, -118)`}>
            <polygon points="0,-6 4,0 0,6 -4,0" fill="#fae5ae" opacity="0.72" />
          </g>
        ))}
      </g>
    </g>
  );
};

/**
 * Symmetrical upper cosmic arms for Avatar (Vishwarupa), rendered inside the
 * breathing torso group so all four arms move and pin together cleanly.
 */
const CosmicAvatarArms: React.FC<{ skin: string; gold: string; t: number; reveal?: number }> = ({
  skin,
  gold,
  t,
  reveal = 1,
}) => {
  const spinChakra = t * 28;
  const lift = (1 - reveal) * 28;
  return (
    <g opacity={Math.min(1, reveal * 1.2)} transform={`translate(0, ${lift})`}>
      {/* Upper-left cosmic arm holding Sudarshana Chakra */}
      <g>
        <line x1="-26" y1="-118" x2="-74" y2="-142" stroke={INK} strokeWidth={15} strokeLinecap="round" />
        <line x1="-26" y1="-118" x2="-74" y2="-142" stroke={skin} strokeWidth={11.2} strokeLinecap="round" />
        <circle cx="-50" cy="-130" r={5} fill={gold} stroke={INK} strokeWidth={1.2} />
        <line x1="-74" y1="-142" x2="-96" y2="-194" stroke={INK} strokeWidth={13} strokeLinecap="round" />
        <line x1="-74" y1="-142" x2="-96" y2="-194" stroke={skin} strokeWidth={9.4} strokeLinecap="round" />
        <circle cx="-26" cy="-118" r={3.2} fill={INK} opacity={0.3} />
        <circle cx="-26" cy="-118" r={1.6} fill={gold} />
        <circle cx="-74" cy="-142" r={3.2} fill={INK} opacity={0.3} />
        <circle cx="-74" cy="-142" r={1.6} fill={gold} />
        <circle cx="-96" cy="-194" r={5.2} fill={skin} stroke={INK} strokeWidth={1.5} />
        {/* Spinning Sudarshana Chakra hovering cleanly above fingertip */}
        <g transform={`translate(-96, -216) rotate(${spinChakra})`}>
          <circle cx="0" cy="0" r="20" fill="#f7d982" opacity="0.18" />
          <circle cx="0" cy="0" r="15" fill="none" stroke={INK} strokeWidth={3.8} />
          <circle cx="0" cy="0" r="15" fill="none" stroke="#f7d982" strokeWidth={2.4} />
          {Array.from({ length: 8 }).map((_, i) => (
            <line
              key={`spoke-${i}`}
              x1="0"
              y1="0"
              x2="0"
              y2="-15"
              stroke="#fae5ae"
              strokeWidth="1.5"
              transform={`rotate(${i * 45})`}
            />
          ))}
          <circle cx="0" cy="0" r="4" fill="#fff3c4" stroke={INK} strokeWidth={1.1} />
        </g>
      </g>

      {/* Upper-right cosmic arm holding Shankha (sacred conch) resting on palm */}
      <g>
        <line x1="26" y1="-118" x2="74" y2="-142" stroke={INK} strokeWidth={15} strokeLinecap="round" />
        <line x1="26" y1="-118" x2="74" y2="-142" stroke={skin} strokeWidth={11.2} strokeLinecap="round" />
        <circle cx="50" cy="-130" r={5} fill={gold} stroke={INK} strokeWidth={1.2} />
        <line x1="74" y1="-142" x2="96" y2="-194" stroke={INK} strokeWidth={13} strokeLinecap="round" />
        <line x1="74" y1="-142" x2="96" y2="-194" stroke={skin} strokeWidth={9.4} strokeLinecap="round" />
        <circle cx="26" cy="-118" r={3.2} fill={INK} opacity={0.3} />
        <circle cx="26" cy="-118" r={1.6} fill={gold} />
        <circle cx="74" cy="-142" r={3.2} fill={INK} opacity={0.3} />
        <circle cx="74" cy="-142" r={1.6} fill={gold} />
        <circle cx="96" cy="-194" r={5.2} fill={skin} stroke={INK} strokeWidth={1.5} />
        <g transform="translate(96, -210) rotate(18)">
          <path
            d="M0,-16 C12,-14 14,2 6,12 C3,16 -3,16 -6,12 C-12,4 -10,-12 0,-16 Z"
            fill="#fbf3df"
            stroke={INK}
            strokeWidth={1.8}
          />
          <path d="M-4,-6 Q2,-2 4,6" fill="none" stroke="#d9aa42" strokeWidth="1.6" strokeLinecap="round" />
          <circle cx="0" cy="-17" r="2.6" fill="#f7d982" stroke={INK} strokeWidth={1} />
        </g>
      </g>
    </g>
  );
};

/**
 * Locked full-body 2D Indian paper-puppet (Kathputli / Tholu Bommalata) rig.
 * Ground origin (x, y) is centered directly at the character's feet.
 */
export const PuppetFigure: React.FC<{
  config: PuppetConfig;
  x: number;
  y: number;
  scale?: number;
  t?: number;
  facing?: "left" | "right" | "front";
  avatara?: boolean;
  heartGlow?: boolean;
  action?: PuppetAction;
  actionProgress?: number;
}> = ({
  config,
  x,
  y,
  scale = 1,
  t = 0,
  facing = "front",
  avatara = false,
  heartGlow = false,
  action = "idle",
  actionProgress = 0,
}) => {
  const p = Math.max(0, Math.min(1, actionProgress));
  const ease = p * p * (3 - 2 * p); // smoothstep

  const breathe = Math.sin(t * 2.0 + x * 0.01) * 1.8;
  const gazeX = facing === "left" ? -3 : facing === "right" ? 3 : 0;

  // Dynamic action transforms matched to narration beats
  let actX = 0;
  let actY = 0;
  let actScale = scale;
  let bodyTilt = 0;
  let headDrop = 0;
  let bowRot = 8;
  let bowY = 0;
  let legStride = 0;
  let reveal = 1;

  if (action === "lower_bow") {
    bowRot = 8 + ease * 46;
    bowY = ease * 32;
    headDrop = ease * 6;
    bodyTilt = (facing === "right" ? 1 : -1) * ease * 5;
  } else if (action === "raise_bow") {
    bowRot = 36 - ease * 34;
    bowY = 20 - ease * 30;
    headDrop = 2 - ease * 4;
    actY = -ease * 4;
  } else if (action === "bow_deep") {
    bodyTilt = (facing === "right" ? 1 : -1) * ease * 11;
    headDrop = ease * 8;
    actY = ease * 8;
  } else if (action === "tremble_grief") {
    actX = Math.sin(t * 22) * 1.6 * (1 - 0.3 * ease);
    headDrop = 5 + Math.sin(t * 4) * 1.2;
    bodyTilt = (facing === "right" ? 1 : -1) * (4 + ease * 4);
  } else if (action === "avatara_rise") {
    reveal = Math.max(0.08, ease);
    actScale = scale * (0.68 + 0.32 * ease);
    actY = (1 - ease) * 34;
  } else if (action === "walk_right") {
    actX = ease * 44;
    actY = -Math.abs(Math.sin(t * 7.5)) * 6;
    legStride = Math.sin(t * 7.5) * 6;
  } else if (action === "walk_left") {
    actX = -ease * 44;
    actY = -Math.abs(Math.sin(t * 7.5)) * 6;
    legStride = Math.sin(t * 7.5) * 6;
  }

  return (
    <g transform={`translate(${x + actX}, ${y + actY}) scale(${actScale})`}>
      {/* Soft ground contact shadow */}
      <ellipse cx="0" cy="4" rx={avatara ? 54 : 44} ry={avatara ? 10 : 8} fill="#090506" opacity="0.52" />

      {/* Cosmic Avatar halo behind body */}
      {avatara ? <CosmicAvatarAura skin={config.skin} gold={config.crown} t={t} reveal={reveal} /> : null}

      {/* Back quiver */}
      {config.hasQuiver ? (
        <g transform="translate(26, -138) rotate(14)">
          <polygon points="-10,-28 10,-28 8,36 -8,36" fill="#593822" stroke={INK} strokeWidth={SW} />
          <line x1="-4" y1="-28" x2="-7" y2="-52" stroke="#d9c39b" strokeWidth="2.8" />
          <line x1="1" y1="-28" x2="1" y2="-56" stroke="#d9c39b" strokeWidth="2.8" />
          <line x1="6" y1="-28" x2="9" y2="-48" stroke="#d9c39b" strokeWidth="2.8" />
        </g>
      ) : null}

      {/* Back curved tail for guardian */}
      {config.hasTail ? (
        <path
          d="M24,-54 Q66,-72 62,-136 Q60,-156 50,-158"
          fill="none"
          stroke={INK}
          strokeWidth={11}
          strokeLinecap="round"
        />
      ) : null}
      {config.hasTail ? (
        <path
          d="M24,-54 Q66,-72 62,-136 Q60,-156 50,-158"
          fill="none"
          stroke={config.skin}
          strokeWidth={7.4}
          strokeLinecap="round"
        />
      ) : null}

      {/* Legs + ankles + feet */}
      <g>
        <g transform={`translate(${legStride}, 0)`}>
          <rect x="-19" y="-56" width="14" height="50" rx="5" fill={config.skin} stroke={INK} strokeWidth={SW} />
          <rect x="-20" y="-13" width="16" height="5" rx="2" fill={config.crown} stroke={INK} strokeWidth={1.2} />
          <ellipse cx="-14" cy="-2" rx="12" ry="5.5" fill={config.skinDark} stroke={INK} strokeWidth={SW} />
        </g>
        <g transform={`translate(${-legStride}, 0)`}>
          <rect x="5" y="-56" width="14" height="50" rx="5" fill={config.skin} stroke={INK} strokeWidth={SW} />
          <rect x="4" y="-13" width="16" height="5" rx="2" fill={config.crown} stroke={INK} strokeWidth={1.2} />
          <ellipse cx="14" cy="-2" rx="12" ry="5.5" fill={config.skinDark} stroke={INK} strokeWidth={SW} />
        </g>
      </g>

      {/* Dhoti skirt / flowing saree + center fold + gold belt */}
      <g>
        {config.isFemale ? (
          <>
            <polygon points="-28,-74 28,-74 38,-6 -38,-6" fill={config.dhoti} stroke={INK} strokeWidth={SW} />
            <polygon points="-12,-72 12,-72 16,-4 -16,-4" fill={config.dhotiFold} stroke={INK} strokeWidth={1.4} />
            <line x1="-36" y1="-10" x2="36" y2="-10" stroke={config.crown} strokeWidth="3.2" />
          </>
        ) : (
          <>
            <polygon points="-28,-74 28,-74 32,-34 -32,-34" fill={config.dhoti} stroke={INK} strokeWidth={SW} />
            <polygon points="-10,-72 10,-72 14,-30 -14,-30" fill={config.dhotiFold} stroke={INK} strokeWidth={1.5} />
          </>
        )}
        {/* Belt (kamarbandh) */}
        <rect x="-29" y="-82" width="58" height="10" rx="3" fill={config.crown} stroke={INK} strokeWidth={SW} />
        <circle cx="-14" cy="-77" r="2.2" fill={config.jewel} />
        <circle cx="0" cy="-77" r="2.6" fill={config.jewel} />
        <circle cx="14" cy="-77" r="2.2" fill={config.jewel} />
      </g>

      {/* Upper body (gentle breathe + action tilt) */}
      <g transform={`translate(0, ${breathe}) rotate(${bodyTilt}, 0, -78)`}>
        {/* Upper cosmic arms behind torso (unified breathing & shoulder pins) */}
        {avatara ? <CosmicAvatarArms skin={config.skin} gold={config.crown} t={t} reveal={reveal} /> : null}

        {/* Torso: graceful tapered silk blouse (female) vs broad royal chest (male) */}
        {config.isFemale ? (
          <>
            <path
              d="M-21,-126 Q0,-128 21,-126 L16,-80 Q0,-76 -16,-80 Z"
              fill={config.blouse ?? config.dhoti}
              stroke={INK}
              strokeWidth={SW}
            />
            {/* Delicate saree pallu drape across torso */}
            <path
              d="M-20,-126 L22,-80 L12,-76 L-24,-112 Z"
              fill={config.sash ?? config.dhotiFold}
              stroke={INK}
              strokeWidth={1.4}
            />
          </>
        ) : (
          <>
            <rect x="-29" y="-128" width="58" height="48" rx="8" fill={config.skin} stroke={INK} strokeWidth={SW} />
            {config.sash ? (
              <path d="M-24,-126 L26,-84 L16,-80 L-29,-114 Z" fill={config.sash} stroke={INK} strokeWidth={1.4} />
            ) : null}
          </>
        )}

        {/* Gold necklaces */}
        <path d="M-19,-124 Q0,-104 19,-124" fill="none" stroke={config.crown} strokeWidth="4" strokeLinecap="round" />
        <path d="M-22,-122 Q0,-90 22,-122" fill="none" stroke={config.crown} strokeWidth="2.4" strokeLinecap="round" />
        <circle cx="0" cy="-103" r="3.2" fill={config.jewel} stroke={INK} strokeWidth="1" />

        {/* Radiant open-heart devotion emblem (Hanuman revealing Rama & Sita inside his heart) */}
        {heartGlow ? (
          <g transform="translate(0, -104)">
            <defs>
              <radialGradient id="heart-devotion-glow" cx="50%" cy="50%" r="50%">
                <stop offset="0%" stopColor="#fff8d6" stopOpacity="0.98" />
                <stop offset="40%" stopColor="#ffd978" stopOpacity="0.72" />
                <stop offset="75%" stopColor="#e89a38" stopOpacity="0.28" />
                <stop offset="100%" stopColor="#e89a38" stopOpacity="0" />
              </radialGradient>
            </defs>
            <circle cx="0" cy="0" r={46 + Math.sin(t * 2.8) * 4} fill="url(#heart-devotion-glow)" />
            <circle cx="0" cy="0" r="22" fill="#fff3c4" stroke="#d99a32" strokeWidth="1.8" opacity="0.92" />
            {/* Tiny divine blue (Rama) & crimson-gold (Sita) silhouettes glowing inside the heart */}
            <circle cx="-6" cy="-5" r="4.2" fill="#4f88bd" stroke={INK} strokeWidth="0.9" />
            <polygon points="-10,12 -6,-1 -2,12" fill="#e3b33a" stroke={INK} strokeWidth="0.8" />
            <circle cx="6" cy="-4.5" r="3.8" fill="#e2b287" stroke={INK} strokeWidth="0.9" />
            <polygon points="2,12 6,-1 10,12" fill="#b52f28" stroke={INK} strokeWidth="0.8" />
            {/* Delicate golden lotus rays around the heart */}
            {Array.from({ length: 8 }).map((_, ri) => (
              <line
                key={`hr-${ri}`}
                x1="0"
                y1="-25"
                x2="0"
                y2="-33"
                stroke="#fff0b8"
                strokeWidth="1.6"
                strokeLinecap="round"
                opacity="0.78"
                transform={`rotate(${ri * 45 + t * 14})`}
              />
            ))}
          </g>
        ) : null}

        {/* Left & Right jointed arms */}
        <JointedArm side="left" pose={config.leftArm} skin={config.skin} gold={config.crown} t={t} slim={config.isFemale} />
        <JointedArm side="right" pose={config.rightArm} skin={config.skin} gold={config.crown} t={t} slim={config.isFemale} />

        {/* Held mace/staff (only when left arm holds staff — prevents floating mace during namaste) */}
        {config.hasStaff && config.leftArm === "hold_staff" ? (
          <g transform="translate(-56, -86) rotate(-10)">
            <line x1="0" y1="-48" x2="0" y2="86" stroke={INK} strokeWidth={8.5} strokeLinecap="round" />
            <line x1="0" y1="-48" x2="0" y2="86" stroke={config.crown} strokeWidth={5} strokeLinecap="round" />
            <circle cx="0" cy="-58" r="16" fill={config.crown} stroke={INK} strokeWidth={SW} />
            <circle cx="0" cy="-58" r="7" fill={config.jewel} opacity="0.65" />
          </g>
        ) : null}

        {/* Held recurve bow (only when right arm holds bow — prevents floating bow during namaste) */}
        {config.hasBow && config.rightArm === "hold_bow" ? (
          <g transform={`translate(66, ${-92 + bowY}) rotate(${bowRot})`}>
            <path d="M-4,-74 Q32,-38 10,0 Q32,38 -4,74" fill="none" stroke={INK} strokeWidth={9} strokeLinecap="round" />
            <path d="M-4,-74 Q32,-38 10,0 Q32,38 -4,74" fill="none" stroke={config.crown} strokeWidth={5} strokeLinecap="round" />
            <line x1="-4" y1="-72" x2="-4" y2="72" stroke="#f0e2c6" strokeWidth="1.6" />
          </g>
        ) : null}

        {/* Neck */}
        <rect
          x={config.isFemale ? -7 : -10}
          y="-144"
          width={config.isFemale ? 14 : 20}
          height="20"
          rx="5"
          fill={config.skin}
          stroke={INK}
          strokeWidth={SW}
        />

        {/* Ears + gold earrings (delicate jhumkas for female) */}
        <circle cx={config.isFemale ? -22 : -26} cy="-166" r={config.isFemale ? 6.5 : 8} fill={config.skin} stroke={INK} strokeWidth={SW} />
        <circle cx={config.isFemale ? 22 : 26} cy="-166" r={config.isFemale ? 6.5 : 8} fill={config.skin} stroke={INK} strokeWidth={SW} />
        {config.isFemale ? (
          <>
            <polygon points="-22,-158 -26,-146 -18,-146" fill={config.crown} stroke={INK} strokeWidth={1.2} />
            <polygon points="22,-158 18,-146 26,-146" fill={config.crown} stroke={INK} strokeWidth={1.2} />
          </>
        ) : (
          <>
            <circle cx="-26" cy="-155" r="4" fill={config.crown} stroke={INK} strokeWidth={1.3} />
            <circle cx="26" cy="-155" r="4" fill={config.crown} stroke={INK} strokeWidth={1.3} />
          </>
        )}

        {/* Hair backing: long flowing hair framing shoulders for female */}
        {config.isFemale ? (
          <path
            d="M-25,-172 Q-27,-196 0,-198 Q27,-196 25,-172 L30,-116 Q18,-110 16,-132 L-16,-132 Q-18,-110 -30,-116 Z"
            fill={config.hair}
            stroke={INK}
            strokeWidth={SW}
          />
        ) : (
          <path d="M-26,-168 Q-28,-194 0,-196 Q28,-194 26,-168 L28,-154 L-28,-154 Z" fill={config.hair} stroke={INK} strokeWidth={SW} />
        )}

        {/* Head */}
        <g transform={`translate(0, ${headDrop})`}>
        <ellipse cx="0" cy="-166" rx={config.isFemale ? 21 : 24} ry={config.isFemale ? 24 : 26} fill={config.skin} stroke={INK} strokeWidth={SW} />

        {/* Eyes & eyebrows */}
        <g transform={`translate(${gazeX * 0.5}, 0)`}>
          <ellipse cx="-9" cy="-168" rx="4.8" ry={config.isFemale ? 3.5 : 3.2} fill="#fbf5e8" stroke={INK} strokeWidth={1.2} />
          <ellipse cx="9" cy="-168" rx="4.8" ry={config.isFemale ? 3.5 : 3.2} fill="#fbf5e8" stroke={INK} strokeWidth={1.2} />
          {config.isFemale ? (
            <>
              <path d="M-14,-169 Q-11,-172.5 -4,-169.5" fill="none" stroke={INK} strokeWidth={1.8} strokeLinecap="round" />
              <path d="M4,-169.5 Q11,-172.5 14,-169" fill="none" stroke={INK} strokeWidth={1.8} strokeLinecap="round" />
            </>
          ) : null}
          <circle cx={-9 + gazeX * 0.4} cy="-168" r="1.9" fill={INK} />
          <circle cx={9 + gazeX * 0.4} cy="-168" r="1.9" fill={INK} />
          <path d={config.isFemale ? "M-14,-175 Q-9,-180 -4,-175.5" : "M-15,-176 Q-9,-179 -4,-176"} fill="none" stroke={INK} strokeWidth={config.isFemale ? 1.4 : 1.8} strokeLinecap="round" />
          <path d={config.isFemale ? "M4,-175.5 Q9,-180 14,-175" : "M4,-176 Q9,-179 15,-176"} fill="none" stroke={INK} strokeWidth={config.isFemale ? 1.4 : 1.8} strokeLinecap="round" />
          {/* Tilak (male) or delicate bindi (female) */}
          {config.isFemale ? (
            <circle cx="0" cy="-178" r="2.2" fill={config.jewel} />
          ) : (
            <>
              <path d="M-3,-185 Q0,-176 3,-185" fill="none" stroke="#f6ebd2" strokeWidth="2.1" strokeLinecap="round" />
              <circle cx="0" cy="-180" r="1.6" fill={config.jewel} />
            </>
          )}
          {/* Gentle nose & calm smile */}
          <path d="M0,-167 L2,-159 L-2,-158" fill="none" stroke={config.skinDark} strokeWidth="1.4" strokeLinecap="round" />
          <path
            d="M-6,-152 Q0,-148 6,-152"
            fill="none"
            stroke={config.isFemale ? "#a8383d" : INK}
            strokeWidth={config.isFemale ? 1.9 : 1.6}
            strokeLinecap="round"
          />
        </g>

        {/* Peacock plume on divine guide */}
        {config.hasPlume ? (
          <g transform="translate(8, -214) rotate(22)">
            <path d="M0,0 Q14,-24 4,-40 Q-12,-24 0,0 Z" fill="#2b6e6c" stroke={INK} strokeWidth={1.4} />
            <ellipse cx="2" cy="-24" rx="4.5" ry="6.5" fill="#1e3a5f" />
            <circle cx="2" cy="-24" r="2.2" fill="#e8c366" />
          </g>
        ) : null}

        {/* Crown: graceful small tiara & hair bun for female, tiered Kathputli cone for male */}
        {config.isFemale ? (
          <g>
            <circle cx="0" cy="-196" r="11" fill={config.hair} stroke={INK} strokeWidth={SW} />
            <path d="M-21,-184 L-12,-206 L0,-212 L12,-206 L21,-184 Z" fill={config.crown} stroke={INK} strokeWidth={SW} />
            <circle cx="0" cy="-192" r="3.2" fill={config.jewel} stroke={INK} strokeWidth={1.1} />
            <circle cx="0" cy="-212" r="3" fill={config.crown} stroke={INK} strokeWidth={1.2} />
            <circle cx="0" cy="-178" r="2.2" fill={config.jewel} />
          </g>
        ) : (
          <g>
            <polygon points="-22,-184 0,-228 22,-184" fill={config.crown} stroke={INK} strokeWidth={SW} />
            <line x1="-16" y1="-196" x2="16" y2="-196" stroke={INK} strokeWidth={1.6} />
            <line x1="-10" y1="-208" x2="10" y2="-208" stroke={INK} strokeWidth={1.6} />
            <circle cx="0" cy="-188" r="3.4" fill={config.jewel} stroke={INK} strokeWidth={1.1} />
            <circle cx="0" cy="-230" r="4" fill={config.crown} stroke={INK} strokeWidth={1.4} />
          </g>
        )}
        </g>
      </g>
    </g>
  );
};
