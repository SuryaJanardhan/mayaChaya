import React from "react";
import { EPICS_H, EPICS_W } from "./PalaceSet";

const INK = "#1a1414";

/**
 * Approved Set #2: Mountain Sunburst (bold geometric peaks, sunburst rays, crescent moon, snow ridge).
 */
export const MountainSunburstSet: React.FC<{ children?: React.ReactNode }> = ({ children }) => (
  <div style={{ position: "relative", width: EPICS_W, height: EPICS_H, overflow: "hidden", backgroundColor: "#142030" }}>
    <svg width={EPICS_W} height={EPICS_H} viewBox={`0 0 ${EPICS_W} ${EPICS_H}`}>
      <defs>
        <linearGradient id="ms-sky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#122136" />
          <stop offset="55%" stopColor="#26435e" />
          <stop offset="100%" stopColor="#3c5e72" />
        </linearGradient>
        <linearGradient id="ms-snow" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#f2ede2" />
          <stop offset="100%" stopColor="#b8c9d6" />
        </linearGradient>
      </defs>

      {/* Sky */}
      <rect width={EPICS_W} height={EPICS_H} fill="url(#ms-sky)" />

      {/* Crisp sunburst rays behind peaks */}
      <g opacity="0.12" transform="translate(360, 620)">
        {Array.from({ length: 12 }).map((_, i) => {
          const a = (i * 30 * Math.PI) / 180;
          const b = ((i * 30 + 13) * Math.PI) / 180;
          return (
            <polygon
              key={i}
              points={`0,0 ${Math.cos(a) * 900},${Math.sin(a) * 900} ${Math.cos(b) * 900},${Math.sin(b) * 900}`}
              fill="#f5dfb0"
            />
          );
        })}
      </g>

      {/* Stars & crescent moon */}
      {[
        [95, 130], [190, 95], [295, 155], [440, 115], [610, 195], [140, 240], [520, 255],
      ].map(([sx, sy], i) => (
        <circle key={i} cx={sx} cy={sy} r={i % 2 === 0 ? 2.4 : 1.5} fill="#fff3d6" opacity="0.85" />
      ))}
      <circle cx="590" cy="275" r="32" fill="#f7e8bc" />
      <circle cx="603" cy="267" r="27" fill="#172a42" />

      {/* Far geometric peaks */}
      <polygon points="-20,886 155,440 345,886" fill="#23374d" stroke={INK} strokeWidth="2" />
      <polygon points="155,440 94,580 155,556 218,582" fill="url(#ms-snow)" stroke={INK} strokeWidth="1.6" />

      <polygon points="210,886 385,375 565,886" fill="#1c2f44" stroke={INK} strokeWidth="2.2" />
      <polygon points="385,375 316,535 385,506 456,538" fill="url(#ms-snow)" stroke={INK} strokeWidth="1.8" />

      <polygon points="435,886 605,465 745,886" fill="#253b52" stroke={INK} strokeWidth="2" />
      <polygon points="605,465 550,590 605,570 660,592" fill="url(#ms-snow)" stroke={INK} strokeWidth="1.6" />

      {/* Soft stylized clouds */}
      <g fill="#f0e7d5" opacity="0.22">
        <rect x="65" y="305" width="125" height="24" rx="12" />
        <rect x="92" y="290" width="68" height="22" rx="11" />
        <rect x="470" y="340" width="110" height="22" rx="11" />
      </g>

      {/* Warm dawn atmospheric horizon glow */}
      <ellipse cx="360" cy="870" rx="420" ry="180" fill="#f0c97e" opacity="0.14" />

      {/* Clean snowy foreground ridge (characters stand on y=886) */}
      <path d="M0,886 L720,886 L720,960 L0,960 Z" fill="#dce5ec" stroke={INK} strokeWidth="2.2" />
      <path d="M0,960 L720,960 L720,1280 L0,1280 Z" fill="#131f2e" />
      <line x1="0" y1="886" x2={EPICS_W} y2="886" stroke="#fff9eb" strokeWidth="2.8" opacity="0.78" />
      <line x1="60" y1="932" x2="660" y2="932" stroke="#f0d998" strokeWidth="1" opacity="0.2" />

      {children}
    </svg>

    <div
      style={{
        position: "absolute",
        inset: 0,
        pointerEvents: "none",
        background: "radial-gradient(ellipse at 50% 42%, rgba(0,0,0,0) 44%, rgba(8,14,22,0.48) 100%)",
      }}
    />
  </div>
);

/**
 * Approved Set #3: River Night (starry sky, distant golden temple spires,
 * shimmering blue river, stone ghat steps, floating diyas).
 */
export const RiverNightSet: React.FC<{ children?: React.ReactNode }> = ({ children }) => (
  <div style={{ position: "relative", width: EPICS_W, height: EPICS_H, overflow: "hidden", backgroundColor: "#0c1529" }}>
    <svg width={EPICS_W} height={EPICS_H} viewBox={`0 0 ${EPICS_W} ${EPICS_H}`}>
      <defs>
        <linearGradient id="rn-sky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#081124" />
          <stop offset="65%" stopColor="#132544" />
          <stop offset="100%" stopColor="#1d3559" />
        </linearGradient>
        <linearGradient id="rn-water" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#1c4a78" />
          <stop offset="100%" stopColor="#0d2342" />
        </linearGradient>
      </defs>

      {/* Starry night sky */}
      <rect width={EPICS_W} height={EPICS_H} fill="url(#rn-sky)" />
      {[
        [75, 110], [160, 185], [240, 88], [320, 210], [415, 125], [510, 190],
        [635, 105], [120, 310], [280, 355], [470, 320], [595, 290], [360, 160],
      ].map(([sx, sy], i) => (
        <circle key={i} cx={sx} cy={sy} r={i % 3 === 0 ? 2.6 : 1.5} fill="#fff4d8" opacity="0.9" />
      ))}

      {/* Glowing crescent moon (lowered clear of title card safe zone) */}
      <circle cx="585" cy="285" r="46" fill="#f7e8bc" opacity="0.16" />
      <circle cx="585" cy="285" r="30" fill="#f7e8bc" />
      <circle cx="598" cy="277" r="25" fill="#0d1b36" />

      {/* Distant golden temple spires silhouette on far bank */}
      <g fill="#d9a13e" stroke={INK} strokeWidth="2">
        <rect x="0" y="608" width={EPICS_W} height="34" fill="#c99335" />
        {/* Left spire */}
        <path d="M115,608 L138,510 L165,510 L188,608 Z" />
        <circle cx="151" cy="500" r="8" fill="#f8d87a" />
        {/* Center tall spire */}
        <path d="M300,608 L338,448 L382,448 L420,608 Z" fill="#e6b042" />
        <circle cx="360" cy="436" r="11" fill="#fff0b8" />
        {/* Right spire */}
        <path d="M532,608 L555,515 L582,515 L605,608 Z" />
        <circle cx="568" cy="505" r="8" fill="#f8d87a" />
      </g>

      {/* River plane */}
      <rect x="0" y="642" width={EPICS_W} height="244" fill="url(#rn-water)" stroke={INK} strokeWidth="2" />
      {/* Shimmering moon reflection ripples */}
      {[680, 720, 765, 815, 855].map((ry, i) => (
        <line
          key={ry}
          x1={520 - i * 16}
          y1={ry}
          x2={600 + i * 16}
          y2={ry}
          stroke="#f5e3b3"
          strokeWidth={2.4 - i * 0.2}
          strokeLinecap="round"
          opacity={0.45 - i * 0.06}
        />
      ))}

      {/* Floating river diyas (placed clear of puppet positions) */}
      {[
        [92, 760], [322, 735], [408, 750], [628, 795],
      ].map(([dx, dy], i) => (
        <g key={i} transform={`translate(${dx}, ${dy})`}>
          <circle cx="0" cy="-6" r="18" fill="#ffcf6b" opacity="0.22" />
          <ellipse cx="0" cy="2" rx="12" ry="4" fill="#9b5626" stroke={INK} strokeWidth="1.2" />
          <path d="M0,0 Q-4,-11 0,-18 Q4,-11 0,0 Z" fill="#ffe18c" />
        </g>
      ))}

      {/* Stone ghat foreground steps (characters stand on y=886) */}
      <rect x="0" y="886" width={EPICS_W} height="34" fill="#5e4b3c" stroke={INK} strokeWidth="2" />
      <rect x="0" y="920" width={EPICS_W} height="48" fill="#3f3128" stroke={INK} strokeWidth="2" />
      <rect x="0" y="968" width={EPICS_W} height="312" fill="#131926" />
      <line x1="0" y1="886" x2={EPICS_W} y2="886" stroke="#e2b45a" strokeWidth="2.2" opacity="0.55" />

      {children}
    </svg>

    <div
      style={{
        position: "absolute",
        inset: 0,
        pointerEvents: "none",
        background: "radial-gradient(ellipse at 50% 44%, rgba(0,0,0,0) 44%, rgba(6,10,20,0.5) 100%)",
      }}
    />
  </div>
);
