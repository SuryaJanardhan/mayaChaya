import React from "react";
import { EPICS_H, EPICS_W } from "./PalaceSet";

export type EpicVfxType =
  | "petals"
  | "sparks"
  | "embers"
  | "rain"
  | "lightning"
  | "rays"
  | "glow_burst"
  | "bow_snap";

export interface EpicVfxConfig {
  type: EpicVfxType;
  /** Optional anchor X in 720x1280 stage coordinates (for glow_burst / bow_snap / rays). */
  x?: number;
  /** Optional anchor Y in 720x1280 stage coordinates. */
  y?: number;
  /** Visual intensity 0..1 (default 0.8). */
  intensity?: number;
  /** Optional hex color override. */
  color?: string;
  /** Start frame relative to beat start (default 0). */
  atFrame?: number;
}

/** Deterministic screen-shake offset (px) triggered by impact VFX. */
export function computeVfxShake(
  vfxList: EpicVfxConfig[] | undefined,
  localFrame: number,
  t: number,
): { x: number; y: number } {
  if (!vfxList || vfxList.length === 0) return { x: 0, y: 0 };
  let amp = 0;
  for (const v of vfxList) {
    if (v.type === "lightning" || v.type === "bow_snap") {
      const start = v.atFrame ?? 8;
      const dt = localFrame - start;
      if (dt >= 0 && dt < 18) {
        const decay = 1 - dt / 18;
        amp = Math.max(amp, 7.5 * (v.intensity ?? 0.85) * decay);
      }
    }
  }
  if (amp <= 0.1) return { x: 0, y: 0 };
  return {
    x: Math.sin(t * 78) * amp,
    y: Math.cos(t * 92) * amp * 0.65,
  };
}

/**
 * Reusable JSON-driven VFX overlay layer for future mayaChaya Shorts.
 * Pure deterministic SVG (zero randomness across renders).
 */
export const EpicVfxLayer: React.FC<{
  vfx?: EpicVfxConfig[];
  localFrame: number;
  t: number;
}> = ({ vfx, localFrame, t }) => {
  if (!vfx || vfx.length === 0) return null;

  return (
    <svg
      width={EPICS_W}
      height={EPICS_H}
      viewBox={`0 0 ${EPICS_W} ${EPICS_H}`}
      style={{ position: "absolute", inset: 0, pointerEvents: "none" }}
    >
      {vfx.map((item, idx) => {
        const intensity = Math.max(0.1, Math.min(1, item.intensity ?? 0.8));
        const ax = item.x ?? 360;
        const ay = item.y ?? 620;
        const start = item.atFrame ?? 0;
        const dt = localFrame - start;

        switch (item.type) {
          case "petals": {
            const color = item.color ?? "#f5b8c2";
            const count = Math.round(14 * intensity);
            return (
              <g key={`vfx-${idx}`}>
                {Array.from({ length: count }).map((_, i) => {
                  const px = (i * 71 + t * (28 + (i % 4) * 9) + Math.sin(t * 1.8 + i) * 18) % (EPICS_W + 40) - 20;
                  const py = (i * 97 + t * (48 + (i % 3) * 14)) % (EPICS_H - 180);
                  const rot = (t * (55 + (i % 5) * 12) + i * 37) % 360;
                  return (
                    <ellipse
                      key={i}
                      cx={px}
                      cy={py}
                      rx={5.5}
                      ry={3}
                      fill={color}
                      opacity={0.72 * intensity}
                      transform={`rotate(${rot} ${px} ${py})`}
                    />
                  );
                })}
              </g>
            );
          }

          case "sparks":
          case "embers": {
            const color = item.color ?? (item.type === "sparks" ? "#ffe38a" : "#ff8b4d");
            const count = Math.round(18 * intensity);
            return (
              <g key={`vfx-${idx}`}>
                {Array.from({ length: count }).map((_, i) => {
                  const px = (i * 83 + Math.sin(t * 2.2 + i * 1.7) * 26 + 720) % EPICS_W;
                  const py = 940 - ((i * 67 + t * (62 + (i % 4) * 18)) % 760);
                  const r = 1.6 + (i % 3) * 0.9;
                  return (
                    <circle
                      key={i}
                      cx={px}
                      cy={py}
                      r={r}
                      fill={color}
                      opacity={(0.35 + 0.4 * Math.abs(Math.sin(t * 4 + i))) * intensity}
                    />
                  );
                })}
              </g>
            );
          }

          case "rain": {
            const color = item.color ?? "#b8d4ec";
            const count = Math.round(36 * intensity);
            return (
              <g key={`vfx-${idx}`} stroke={color} strokeLinecap="round">
                {Array.from({ length: count }).map((_, i) => {
                  const x = (i * 41 + t * 55) % (EPICS_W + 60) - 30;
                  const y = (i * 89 + t * (460 + (i % 3) * 90)) % EPICS_H;
                  return (
                    <line
                      key={i}
                      x1={x}
                      y1={y}
                      x2={x - 9}
                      y2={y + 34}
                      strokeWidth={i % 3 === 0 ? 1.8 : 1.1}
                      opacity={0.34 * intensity}
                    />
                  );
                })}
              </g>
            );
          }

          case "rays": {
            const color = item.color ?? "#f8dc94";
            return (
              <g key={`vfx-${idx}`} transform={`translate(${ax}, ${ay})`} opacity={0.18 * intensity}>
                {Array.from({ length: 10 }).map((_, i) => {
                  const a = ((i * 36 + t * 6) * Math.PI) / 180;
                  const b = a + 0.16;
                  return (
                    <polygon
                      key={i}
                      points={`0,0 ${Math.cos(a) * 680},${Math.sin(a) * 680} ${Math.cos(b) * 680},${Math.sin(b) * 680}`}
                      fill={color}
                    />
                  );
                })}
              </g>
            );
          }

          case "glow_burst": {
            const color = item.color ?? "#ffe699";
            const p = dt >= 0 ? Math.min(1, dt / 26) : 0;
            const pulse = 0.85 + 0.15 * Math.sin(t * 5);
            const r = (95 + p * 140) * pulse;
            const gid = `vfx-glow-${idx}`;
            return (
              <g key={`vfx-${idx}`} opacity={(dt >= 0 ? 1 - p * 0.35 : 0) * intensity}>
                <defs>
                  <radialGradient id={gid} cx="50%" cy="50%" r="50%">
                    <stop offset="0%" stopColor="#fff9df" stopOpacity="0.82" />
                    <stop offset="45%" stopColor={color} stopOpacity="0.32" />
                    <stop offset="100%" stopColor={color} stopOpacity="0" />
                  </radialGradient>
                </defs>
                <circle cx={ax} cy={ay} r={r} fill={`url(#${gid})`} />
              </g>
            );
          }

          case "lightning": {
            const startL = item.atFrame ?? 8;
            const dtl = localFrame - startL;
            if (dtl < 0 || dtl > 16) return null;
            const flash = Math.max(0, 1 - dtl / 16) * intensity;
            return (
              <g key={`vfx-${idx}`}>
                <rect width={EPICS_W} height={EPICS_H} fill="#eef6ff" opacity={0.28 * flash} />
                <polyline
                  points={`${ax},0 ${ax - 24},190 ${ax + 18},360 ${ax - 32},560 ${ax + 8},${ay}`}
                  fill="none"
                  stroke="#fffbe8"
                  strokeWidth={5.5 * flash + 1.5}
                  strokeLinejoin="round"
                  opacity={flash}
                />
              </g>
            );
          }

          case "bow_snap": {
            const startB = item.atFrame ?? 10;
            const dtb = localFrame - startB;
            if (dtb < 0 || dtb > 28) return null;
            const p = dtb / 28;
            const fade = Math.max(0, 1 - p) * intensity;
            return (
              <g key={`vfx-${idx}`} transform={`translate(${ax}, ${ay})`} opacity={fade}>
                <circle r={24 + p * 165} fill="none" stroke="#ffe599" strokeWidth={4 * (1 - p) + 1} />
                <line x1={-12 - p * 48} y1={-8 - p * 36} x2={-62 - p * 70} y2={24 - p * 12} stroke="#d9a13e" strokeWidth="5" strokeLinecap="round" />
                <line x1={12 + p * 48} y1={-8 - p * 36} x2={62 + p * 70} y2={24 - p * 12} stroke="#d9a13e" strokeWidth="5" strokeLinecap="round" />
                {Array.from({ length: 8 }).map((_, i) => {
                  const a = (i * 45 * Math.PI) / 180;
                  const d = 18 + p * 110;
                  return (
                    <circle key={i} cx={Math.cos(a) * d} cy={Math.sin(a) * d} r={3.2 * (1 - p) + 1} fill="#fff4cf" />
                  );
                })}
              </g>
            );
          }

          default:
            return null;
        }
      })}
    </svg>
  );
};
