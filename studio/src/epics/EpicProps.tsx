import React from "react";

const INK = "#1a1414";

export type EpicWeaponId =
  | "bow_gold"
  | "gada_gold"
  | "trishul"
  | "chakra_disc"
  | "shankha_shell"
  | "vel_spear"
  | "sword_curved"
  | "bansuri_flute";

export type EpicItemId =
  | "diya_stand"
  | "homa_fire"
  | "lotus_pedestal"
  | "kalash_pot"
  | "scroll_granth"
  | "royal_crown"
  | "paduka_sandals"
  | "banyan_tree"
  | "floating_stone"
  | "chariot_wheel";

export type EpicPropId = EpicWeaponId | EpicItemId;

export interface EpicPropPlacement {
  id: EpicPropId;
  x: number;
  y: number;
  scale?: number;
  rotation?: number;
}

/**
 * Reusable generic SVG prop & weapon library for mayaChaya (0 story-specific names).
 * Every prop renders cleanly inside the 720x1280 stage coordinate space.
 */
export const EpicProp: React.FC<{
  id: EpicPropId;
  x: number;
  y: number;
  scale?: number;
  rotation?: number;
  t?: number;
}> = ({ id, x, y, scale = 1, rotation = 0, t = 0 }) => {
  const glowPulse = 0.22 + 0.08 * Math.sin(t * 3.1);
  const flicker = 1 + 0.08 * Math.sin(t * 9.5);

  const renderShape = () => {
    switch (id) {
      case "bow_gold":
        return (
          <g>
            <path d="M-6,-56 Q26,0 -6,56" fill="none" stroke="#f0c052" strokeWidth="6" strokeLinecap="round" />
            <path d="M-6,-56 Q26,0 -6,56" fill="none" stroke={INK} strokeWidth="1.6" strokeLinecap="round" />
            <line x1="-6" y1="-54" x2="-6" y2="54" stroke="#fff3d1" strokeWidth="1.6" />
          </g>
        );
      case "gada_gold":
        return (
          <g>
            <rect x="-4" y="-36" width="8" height="72" rx="3" fill="#c99335" stroke={INK} strokeWidth="1.8" />
            <circle cx="0" cy="-38" r="18" fill="#f0c154" stroke={INK} strokeWidth="2.2" />
            <path d="M-12,-46 L0,-58 L12,-46" fill="#ffd978" stroke={INK} strokeWidth="1.6" />
            <circle cx="0" cy="-38" r="7" fill="#b83b2c" />
          </g>
        );
      case "trishul":
        return (
          <g>
            <line x1="0" y1="54" x2="0" y2="-56" stroke="#d8dde3" strokeWidth="5.5" strokeLinecap="round" />
            <path d="M-20,-28 Q-20,-52 -16,-60 M20,-28 Q20,-52 16,-60 M-20,-28 Q0,-12 20,-28" fill="none" stroke="#e8ecf0" strokeWidth="4.8" strokeLinecap="round" />
            <polygon points="0,-72 -6,-52 6,-52" fill="#ffe08c" stroke={INK} strokeWidth="1.6" />
          </g>
        );
      case "chakra_disc":
        return (
          <g transform={`rotate(${(t * 90) % 360})`}>
            <circle r="32" fill="#ffd96a" opacity={glowPulse} />
            <circle r="22" fill="none" stroke="#f7cb5c" strokeWidth="5.5" />
            <circle r="22" fill="none" stroke={INK} strokeWidth="1.6" />
            <circle r="8" fill="#ffe89c" stroke={INK} strokeWidth="1.4" />
            {Array.from({ length: 8 }).map((_, i) => {
              const a = (i * 45 * Math.PI) / 180;
              return <line key={i} x1={Math.cos(a) * 8} y1={Math.sin(a) * 8} x2={Math.cos(a) * 22} y2={Math.sin(a) * 22} stroke="#fff0b8" strokeWidth="2.4" />;
            })}
          </g>
        );
      case "shankha_shell":
        return (
          <g>
            <path d="M-22,12 Q-26,-16 4,-22 Q26,-24 28,-2 Q26,18 -4,20 Z" fill="#fff5e0" stroke={INK} strokeWidth="2" />
            <path d="M-8,12 Q4,-8 18,-4" fill="none" stroke="#e0c392" strokeWidth="2.2" />
            <circle cx="-18" cy="10" r="6" fill="#e8b946" stroke={INK} strokeWidth="1.4" />
          </g>
        );
      case "vel_spear":
        return (
          <g>
            <line x1="0" y1="58" x2="0" y2="-32" stroke="#d9a13e" strokeWidth="5" strokeLinecap="round" />
            <path d="M0,-68 Q18,-40 0,-20 Q-18,-40 0,-68 Z" fill="#f7cb5c" stroke={INK} strokeWidth="2" />
            <circle cx="0" cy="-42" r="3.5" fill="#b52f28" />
          </g>
        );
      case "sword_curved":
        return (
          <g>
            <path d="M-6,18 Q18,-14 14,-58 Q2,-32 -12,14 Z" fill="#cfd6de" stroke={INK} strokeWidth="2" />
            <rect x="-18" y="14" width="24" height="6" rx="3" fill="#e8b946" stroke={INK} strokeWidth="1.6" />
            <rect x="-9" y="20" width="7" height="22" rx="2" fill="#8f2c24" stroke={INK} strokeWidth="1.6" />
          </g>
        );
      case "bansuri_flute":
        return (
          <g transform="rotate(-18)">
            <rect x="-44" y="-5" width="88" height="10" rx="5" fill="#d9a95b" stroke={INK} strokeWidth="1.8" />
            {[-18, -6, 6, 18, 30].map((hx) => (
              <circle key={hx} cx={hx} cy="0" r="2.1" fill="#3a2310" />
            ))}
            <rect x="-32" y="-5.5" width="4" height="11" fill="#b52f28" />
          </g>
        );
      case "diya_stand":
        return (
          <g>
            <circle cx="0" cy="-64" r={30 * flicker} fill="#ffcf6b" opacity={glowPulse} />
            <rect x="-4" y="-50" width="8" height="50" fill="#c99335" stroke={INK} strokeWidth="1.8" />
            <ellipse cx="0" cy="0" rx="20" ry="7" fill="#b58028" stroke={INK} strokeWidth="1.8" />
            <ellipse cx="0" cy="-50" rx="18" ry="6" fill="#e8b946" stroke={INK} strokeWidth="1.8" />
            <path d={`M0,${-74 * flicker} Q8,-58 0,-52 Q-8,-58 0,${-74 * flicker} Z`} fill="#ffe282" />
          </g>
        );
      case "homa_fire":
        return (
          <g>
            <circle cx="0" cy="-34" r={46 * flicker} fill="#ff9f43" opacity={glowPulse} />
            <rect x="-44" y="-12" width="88" height="16" fill="#a86238" stroke={INK} strokeWidth="2" />
            <rect x="-34" y="-22" width="68" height="12" fill="#8f4f2a" stroke={INK} strokeWidth="2" />
            <path d={`M-20,-20 Q-10,-52 0,${-64 * flicker} Q10,-52 20,-20 Z`} fill="#ff7b29" />
            <path d={`M-10,-20 Q0,${-50 * flicker} 10,-20 Z`} fill="#ffe078" />
          </g>
        );
      case "lotus_pedestal":
        return (
          <g>
            <ellipse cx="0" cy="0" rx="52" ry="12" fill="#e8b946" stroke={INK} strokeWidth="2" />
            {[-30, -15, 0, 15, 30].map((px, i) => (
              <path key={px} d={`M${px},-2 Q${px - 10},-28 ${px},-32 Q${px + 10},-28 ${px},-2 Z`} fill={i % 2 === 0 ? "#e87898" : "#f29fb5"} stroke={INK} strokeWidth="1.5" />
            ))}
          </g>
        );
      case "kalash_pot":
        return (
          <g>
            <ellipse cx="0" cy="-16" rx="22" ry="20" fill="#d99f36" stroke={INK} strokeWidth="2" />
            <rect x="-12" y="-38" width="24" height="10" rx="3" fill="#e8b946" stroke={INK} strokeWidth="1.8" />
            <path d="M-22,-36 Q-12,-48 -4,-38 M22,-36 Q12,-48 4,-38" fill="none" stroke="#4f8f45" strokeWidth="5" strokeLinecap="round" />
            <circle cx="0" cy="-46" r="10" fill="#8c542b" stroke={INK} strokeWidth="1.8" />
          </g>
        );
      case "scroll_granth":
        return (
          <g>
            <rect x="-34" y="-14" width="68" height="28" rx="4" fill="#f5e6c4" stroke={INK} strokeWidth="2" />
            <line x1="-22" y1="-5" x2="22" y2="-5" stroke="#8f6532" strokeWidth="2" />
            <line x1="-22" y1="4" x2="16" y2="4" stroke="#8f6532" strokeWidth="2" />
            <rect x="-40" y="-18" width="8" height="36" rx="3" fill="#a64028" stroke={INK} strokeWidth="1.6" />
            <rect x="32" y="-18" width="8" height="36" rx="3" fill="#a64028" stroke={INK} strokeWidth="1.6" />
          </g>
        );
      case "royal_crown":
        return (
          <g>
            <ellipse cx="0" cy="4" rx="36" ry="10" fill="#9e242c" stroke={INK} strokeWidth="1.8" />
            <path d="M-24,0 L-20,-28 L-8,-14 L0,-36 L8,-14 L20,-28 L24,0 Z" fill="#f2c44c" stroke={INK} strokeWidth="2" />
            <circle cx="0" cy="-12" r="4.5" fill="#c92a2a" />
          </g>
        );
      case "paduka_sandals":
        return (
          <g>
            <circle cx="0" cy="-6" r="36" fill="#ffe08c" opacity={glowPulse * 0.7} />
            <ellipse cx="-16" cy="0" rx="12" ry="22" fill="#8f5428" stroke={INK} strokeWidth="2" />
            <ellipse cx="16" cy="0" rx="12" ry="22" fill="#8f5428" stroke={INK} strokeWidth="2" />
            <circle cx="-16" cy="-8" r="3.5" fill="#e8b946" />
            <circle cx="16" cy="-8" r="3.5" fill="#e8b946" />
          </g>
        );
      case "banyan_tree":
        return (
          <g>
            <rect x="-12" y="-90" width="24" height="90" fill="#593a22" stroke={INK} strokeWidth="2" />
            <ellipse cx="0" cy="-118" rx="68" ry="42" fill="#2e5232" stroke={INK} strokeWidth="2" />
            <ellipse cx="-38" cy="-102" rx="36" ry="26" fill="#244228" stroke={INK} strokeWidth="1.8" />
            <ellipse cx="38" cy="-102" rx="36" ry="26" fill="#244228" stroke={INK} strokeWidth="1.8" />
            <line x1="-36" y1="-82" x2="-36" y2="0" stroke="#614229" strokeWidth="3" />
            <line x1="36" y1="-82" x2="36" y2="0" stroke="#614229" strokeWidth="3" />
          </g>
        );
      case "floating_stone":
        return (
          <g>
            <ellipse cx="0" cy="4" rx="46" ry="18" fill="#888e96" stroke={INK} strokeWidth="2" />
            <ellipse cx="0" cy="0" rx="42" ry="12" fill="#a8aeb5" />
            <circle cx="0" cy="0" r="32" fill="#ffe599" opacity={glowPulse * 0.4} />
          </g>
        );
      case "chariot_wheel":
        return (
          <g>
            <circle r="44" fill="none" stroke="#c99335" strokeWidth="9" />
            <circle r="44" fill="none" stroke={INK} strokeWidth="2" />
            {Array.from({ length: 8 }).map((_, i) => {
              const a = (i * 45 * Math.PI) / 180;
              return <line key={i} x1="0" y1="0" x2={Math.cos(a) * 40} y2={Math.sin(a) * 40} stroke="#e8b946" strokeWidth="3.5" />;
            })}
            <circle r="11" fill="#f2c44c" stroke={INK} strokeWidth="2" />
          </g>
        );
      default:
        return null;
    }
  };

  return (
    <g transform={`translate(${x}, ${y}) rotate(${rotation}) scale(${scale})`}>
      {renderShape()}
    </g>
  );
};
