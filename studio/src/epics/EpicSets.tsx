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

/**
 * Set #4: Forest Ashram (banyan canopy, warm golden sun shafts, hanging roots, mossy stone dais).
 */
export const ForestAshramSet: React.FC<{ children?: React.ReactNode }> = ({ children }) => (
  <div style={{ position: "relative", width: EPICS_W, height: EPICS_H, overflow: "hidden", backgroundColor: "#142119" }}>
    <svg width={EPICS_W} height={EPICS_H} viewBox={`0 0 ${EPICS_W} ${EPICS_H}`}>
      <defs>
        <linearGradient id="fa-sky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#1c3528" />
          <stop offset="55%" stopColor="#355e42" />
          <stop offset="100%" stopColor="#6a8559" />
        </linearGradient>
        <linearGradient id="fa-shaft" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#ffe7a8" stopOpacity="0.28" />
          <stop offset="100%" stopColor="#ffe7a8" stopOpacity="0" />
        </linearGradient>
      </defs>

      <rect width={EPICS_W} height={EPICS_H} fill="url(#fa-sky)" />

      {/* Warm golden sunlight shafts */}
      <polygon points="210,0 320,0 440,886 150,886" fill="url(#fa-shaft)" />
      <polygon points="430,0 525,0 640,886 410,886" fill="url(#fa-shaft)" />

      {/* Far soft tree trunks */}
      <rect x="85" y="210" width="42" height="676" fill="#2c241b" stroke={INK} strokeWidth="2" />
      <rect x="595" y="190" width="46" height="696" fill="#261f17" stroke={INK} strokeWidth="2" />
      <rect x="260" y="340" width="24" height="546" fill="#2e2a20" opacity="0.55" />
      <rect x="465" y="330" width="26" height="556" fill="#2e2a20" opacity="0.55" />

      {/* Banyan canopy silhouettes */}
      <ellipse cx="140" cy="215" rx="185" ry="95" fill="#1b3a26" stroke={INK} strokeWidth="2" />
      <ellipse cx="585" cy="205" rx="190" ry="100" fill="#1b3a26" stroke={INK} strokeWidth="2" />
      <ellipse cx="360" cy="145" rx="260" ry="88" fill="#163020" stroke={INK} strokeWidth="2" />

      {/* Hanging aerial roots */}
      {[120, 155, 560, 600].map((rx, i) => (
        <line key={i} x1={rx} y1={240} x2={rx + (i % 2 === 0 ? 6 : -6)} y2={760} stroke="#4b3a29" strokeWidth="4" opacity="0.72" />
      ))}

      {/* Quiet moss & stone forest ground */}
      <path d="M0,886 L720,886 L720,960 L0,960 Z" fill="#3a4c32" stroke={INK} strokeWidth="2.2" />
      <path d="M0,960 L720,960 L720,1280 L0,1280 Z" fill="#141e15" />
      <line x1="0" y1="886" x2={EPICS_W} y2="886" stroke="#d9c68a" strokeWidth="2.2" opacity="0.6" />

      {children}
    </svg>
    <div style={{ position: "absolute", inset: 0, pointerEvents: "none", background: "radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 44%, rgba(8,14,10,0.48) 100%)" }} />
  </div>
);

/**
 * Set #5: Battlefield Dusk (amber-crimson sky, distant war banners & spears, dust ridge).
 */
export const BattlefieldDuskSet: React.FC<{ children?: React.ReactNode }> = ({ children }) => (
  <div style={{ position: "relative", width: EPICS_W, height: EPICS_H, overflow: "hidden", backgroundColor: "#24110f" }}>
    <svg width={EPICS_W} height={EPICS_H} viewBox={`0 0 ${EPICS_W} ${EPICS_H}`}>
      <defs>
        <linearGradient id="bd-sky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#2b1218" />
          <stop offset="48%" stopColor="#8a3324" />
          <stop offset="82%" stopColor="#d97b38" />
          <stop offset="100%" stopColor="#f0b65c" />
        </linearGradient>
      </defs>

      <rect width={EPICS_W} height={EPICS_H} fill="url(#bd-sky)" />

      {/* Low setting crimson sun */}
      <circle cx="360" cy="610" r="118" fill="#ffe194" opacity="0.22" />
      <circle cx="360" cy="610" r="82" fill="#f7ca72" opacity="0.88" />

      {/* Distant rolling ridge */}
      <path d="M0,740 Q180,680 360,720 Q540,760 720,700 L720,886 L0,886 Z" fill="#4f1e1a" stroke={INK} strokeWidth="2" />

      {/* Silhouetted war standards & spears */}
      {[78, 128, 592, 646].map((bx, i) => (
        <g key={i} transform={`translate(${bx}, 610)`} opacity="0.85">
          <line x1="0" y1="0" x2="0" y2="276" stroke="#1f0d0c" strokeWidth="4" />
          <polygon points="0,8 38,24 0,46" fill={i % 2 === 0 ? "#a3221c" : "#cf7a26"} stroke={INK} strokeWidth="1.4" />
        </g>
      ))}

      {/* Dusty ochre battlefield ground */}
      <path d="M0,886 L720,886 L720,960 L0,960 Z" fill="#5e3222" stroke={INK} strokeWidth="2.2" />
      <path d="M0,960 L720,960 L720,1280 L0,1280 Z" fill="#1e0f0c" />
      <line x1="0" y1="886" x2={EPICS_W} y2="886" stroke="#f0b65c" strokeWidth="2.4" opacity="0.7" />

      {children}
    </svg>
    <div style={{ position: "absolute", inset: 0, pointerEvents: "none", background: "radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 42%, rgba(18,6,6,0.52) 100%)" }} />
  </div>
);

/**
 * Set #6: Ocean Shore (deep indigo twilight sky, glowing moon path, stylized waves, sandy shore).
 */
export const OceanShoreSet: React.FC<{ children?: React.ReactNode }> = ({ children }) => (
  <div style={{ position: "relative", width: EPICS_W, height: EPICS_H, overflow: "hidden", backgroundColor: "#0c192b" }}>
    <svg width={EPICS_W} height={EPICS_H} viewBox={`0 0 ${EPICS_W} ${EPICS_H}`}>
      <defs>
        <linearGradient id="os-sky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#091326" />
          <stop offset="65%" stopColor="#163259" />
          <stop offset="100%" stopColor="#264f78" />
        </linearGradient>
        <linearGradient id="os-sea" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#1d5685" />
          <stop offset="100%" stopColor="#0e2c4d" />
        </linearGradient>
      </defs>

      <rect width={EPICS_W} height={EPICS_H} fill="url(#os-sky)" />
      {[[110, 140], [210, 95], [330, 175], [460, 110], [600, 185], [160, 290], [520, 285]].map(([sx, sy], i) => (
        <circle key={i} cx={sx} cy={sy} r={i % 2 === 0 ? 2.4 : 1.5} fill="#fff4d8" opacity="0.88" />
      ))}

      {/* Large serene moon over horizon */}
      <circle cx="360" cy="430" r="64" fill="#f7e8bc" opacity="0.14" />
      <circle cx="360" cy="430" r="38" fill="#f7e8bc" />

      {/* Ocean band & stylized wave crests */}
      <rect x="0" y="610" width={EPICS_W} height="276" fill="url(#os-sea)" stroke={INK} strokeWidth="2" />
      {[655, 705, 755, 805, 848].map((wy, i) => (
        <path
          key={wy}
          d={`M0,${wy} Q180,${wy - 10} 360,${wy} Q540,${wy + 10} 720,${wy}`}
          fill="none"
          stroke={i < 2 ? "#f5e3b3" : "#7ec0e6"}
          strokeWidth={2.2 - i * 0.2}
          opacity={0.45 - i * 0.05}
        />
      ))}

      {/* Sandy twilight shore dais */}
      <path d="M0,886 L720,886 L720,960 L0,960 Z" fill="#8f7859" stroke={INK} strokeWidth="2.2" />
      <path d="M0,960 L720,960 L720,1280 L0,1280 Z" fill="#121c29" />
      <line x1="0" y1="886" x2={EPICS_W} y2="886" stroke="#f5e3b3" strokeWidth="2.4" opacity="0.6" />

      {children}
    </svg>
    <div style={{ position: "absolute", inset: 0, pointerEvents: "none", background: "radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 44%, rgba(6,10,20,0.5) 100%)" }} />
  </div>
);
