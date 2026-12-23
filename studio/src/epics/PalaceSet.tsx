import React from "react";

export const EPICS_W = 720;
export const EPICS_H = 1280;

const INK = "#1a1110";

const FloorDiya: React.FC<{ x: number; y: number; scale?: number }> = ({ x, y, scale = 1 }) => (
  <g transform={`translate(${x}, ${y}) scale(${scale})`}>
    <circle cx="0" cy="-28" r="42" fill="#ffcf6b" opacity="0.22" />
    <rect x="-5" y="-12" width="10" height="72" fill="#9b6a2c" stroke={INK} strokeWidth="1.6" />
    <ellipse cx="0" cy="60" rx="18" ry="6" fill="#7a4f1f" stroke={INK} strokeWidth="1.6" />
    <path d="M-24,-14 Q0,2 24,-14 L18,-20 L-18,-20 Z" fill="#c98e3a" stroke={INK} strokeWidth="1.8" />
    <path d="M0,-20 Q-8,-36 0,-52 Q8,-36 0,-20 Z" fill="#ffe18c" stroke="#c96b20" strokeWidth="1.3" />
  </g>
);

const PillarMedallion: React.FC<{ x: number; y: number }> = ({ x, y }) => (
  <g transform={`translate(${x}, ${y})`}>
    <circle cx="0" cy="0" r="18" fill="#5e231c" stroke="#a66a32" strokeWidth="2" />
    <circle cx="0" cy="0" r="11" fill="#8f3626" stroke="#e2a84a" strokeWidth="1.4" />
    <circle cx="0" cy="0" r="4.5" fill="#f0c46c" />
  </g>
);

/**
 * Approved Set #1: Layered Palace Arch at Night (inspired by Kathputli / 2D Epic puppet staging).
 * Includes starry crescent moon window, concentric golden archway, medallion pillars,
 * crimson draped curtains, glowing floor diyas, stone steps, and subtle warm grain.
 */
export const PalaceArchSet: React.FC<{ children?: React.ReactNode }> = ({ children }) => (
  <div style={{ position: "relative", width: EPICS_W, height: EPICS_H, overflow: "hidden", backgroundColor: "#1b0d0d" }}>
    <svg width={EPICS_W} height={EPICS_H} viewBox={`0 0 ${EPICS_W} ${EPICS_H}`}>
      <defs>
        <linearGradient id="ep-wall" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#2b1212" />
          <stop offset="55%" stopColor="#3d1916" />
          <stop offset="100%" stopColor="#1b0b0b" />
        </linearGradient>
        <linearGradient id="ep-night" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#0f2342" />
          <stop offset="100%" stopColor="#1d406b" />
        </linearGradient>
        <radialGradient id="ep-arch-glow" cx="50%" cy="62%" r="55%">
          <stop offset="0%" stopColor="#f8cc6e" stopOpacity="0.92" />
          <stop offset="52%" stopColor="#d97a2e" stopOpacity="0.62" />
          <stop offset="100%" stopColor="#632018" stopOpacity="0.3" />
        </radialGradient>
        <linearGradient id="ep-curtain" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0%" stopColor="#591212" />
          <stop offset="45%" stopColor="#992420" />
          <stop offset="100%" stopColor="#4f0f0f" />
        </linearGradient>
      </defs>

      {/* Deep maroon palace wall */}
      <rect width={EPICS_W} height={EPICS_H} fill="url(#ep-wall)" />

      {/* Left & Right decorative medallion pillars */}
      <rect x="64" y="180" width="54" height="710" fill="#471a16" stroke={INK} strokeWidth="2.2" />
      <rect x="602" y="180" width="54" height="710" fill="#471a16" stroke={INK} strokeWidth="2.2" />
      {[270, 390, 510, 630, 750].map((py) => (
        <React.Fragment key={py}>
          <PillarMedallion x={91} y={py} />
          <PillarMedallion x={629} y={py} />
        </React.Fragment>
      ))}

      {/* Upper starry crescent moon window */}
      <g>
        <path
          d="M250,350 L250,185 Q360,72 470,185 L470,350 Z"
          fill="url(#ep-night)"
          stroke="#d9a13e"
          strokeWidth="6"
        />
        {[
          [285, 190], [320, 155], [395, 148], [435, 192],
          [275, 250], [315, 225], [440, 260], [360, 275],
          [295, 310], [425, 312], [345, 185], [410, 225],
        ].map(([sx, sy], i) => (
          <circle key={i} cx={sx} cy={sy} r={i % 3 === 0 ? 2.4 : 1.5} fill="#fff3d6" opacity="0.88" />
        ))}
        {/* Crisp crescent moon */}
        <circle cx="385" cy="205" r="30" fill="#f7e8bc" />
        <circle cx="397" cy="196" r="25" fill="#132c52" />
      </g>

      {/* Concentric golden glowing palace archway behind characters */}
      <g>
        <path
          d="M150,890 L150,510 Q360,310 570,510 L570,890 Z"
          fill="#8f291c"
          stroke={INK}
          strokeWidth="2.5"
        />
        <path
          d="M174,890 L174,524 Q360,348 546,524 L546,890 Z"
          fill="#cc6828"
          stroke="#f0c05a"
          strokeWidth="3"
        />
        <path
          d="M198,890 L198,538 Q360,384 522,538 L522,890 Z"
          fill="url(#ep-arch-glow)"
        />
        {/* Crest medallion above arch */}
        <circle cx="360" cy="368" r="26" fill="#e6b042" stroke={INK} strokeWidth="2.5" />
        <circle cx="360" cy="368" r="16" fill="#9c2c22" stroke={INK} strokeWidth="1.5" />
        <circle cx="360" cy="368" r="7" fill="#fff0c0" />
      </g>

      {/* Draped crimson curtains on far edges */}
      <path d="M0,0 L76,0 L62,890 L0,890 Z" fill="url(#ep-curtain)" stroke={INK} strokeWidth="2" />
      <path d="M644,0 L720,0 L720,890 L658,890 Z" fill="url(#ep-curtain)" stroke={INK} strokeWidth="2" />

      {/* Floor diyas flanking the arch (clear of puppets) */}
      <FloorDiya x={116} y={830} scale={0.92} />
      <FloorDiya x={604} y={830} scale={0.92} />

      {/* Stone dais & stepped floor */}
      <rect x="0" y="886" width={EPICS_W} height="34" fill="#4f2419" stroke={INK} strokeWidth="2" />
      <rect x="0" y="920" width={EPICS_W} height="48" fill="#3b1912" stroke={INK} strokeWidth="2" />
      <rect x="0" y="968" width={EPICS_W} height="312" fill="#210d0a" />
      <line x1="0" y1="886" x2={EPICS_W} y2="886" stroke="#d9a13e" strokeWidth="2.4" opacity="0.65" />

      {/* Foreground children (puppets & props stand directly on y=886) */}
      {children}
    </svg>

    {/* Subtle warm grain + vignette finish */}
    <div
      style={{
        position: "absolute",
        inset: 0,
        pointerEvents: "none",
        background: "radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 42%, rgba(12,4,4,0.52) 100%)",
      }}
    />
    <svg
      width={EPICS_W}
      height={EPICS_H}
      style={{ position: "absolute", inset: 0, pointerEvents: "none", opacity: 0.05, mixBlendMode: "overlay" }}
    >
      <filter id="ep-grain">
        <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed={3} />
      </filter>
      <rect width={EPICS_W} height={EPICS_H} filter="url(#ep-grain)" fill="#fff" />
    </svg>
  </div>
);
