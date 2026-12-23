import React from "react";

const WORDS_PER_LINE = 4;

/**
 * Single-line divine, peaceful Shorts subtitle bar:
 * - Chunks sentences into short 3-4 word single lines (never a wall of text)
 * - Soft frosted dark pill with delicate golden hairline border & diamond accents
 * - Calm ivory typography with gentle warm-gold active word glow
 */
export const ShortsCaptions: React.FC<{
  words: string[];
  activeIndex: number;
  highlightColor?: string;
  top?: string;
}> = ({ words, activeIndex, highlightColor = "#f7d982", top = "77%" }) => {
  if (words.length === 0) return null;
  const safeIdx = activeIndex >= 0 ? Math.min(activeIndex, words.length - 1) : 0;
  const chunkStart = Math.floor(safeIdx / WORDS_PER_LINE) * WORDS_PER_LINE;
  const chunkWords = words.slice(chunkStart, chunkStart + WORDS_PER_LINE);
  const localActive = activeIndex >= 0 ? activeIndex - chunkStart : -1;

  return (
    <div
      style={{
        position: "absolute",
        top,
        left: 28,
        right: 28,
        display: "flex",
        justifyContent: "center",
        pointerEvents: "none",
      }}
    >
      <div
        style={{
          display: "inline-flex",
          alignItems: "center",
          gap: 12,
          padding: "11px 26px",
          borderRadius: 999,
          background: "rgba(14, 10, 14, 0.62)",
          border: "1px solid rgba(248, 214, 128, 0.6)",
          boxShadow: "0 0 28px rgba(248, 214, 128, 0.2), 0 6px 22px rgba(0, 0, 0, 0.52)",
          backdropFilter: "blur(6px)",
          whiteSpace: "nowrap",
        }}
      >
        <span style={{ color: "#fae090", fontSize: 10, opacity: 0.92 }}>✦</span>
        <div
          style={{
            fontFamily: "'Liberation Serif', Georgia, serif",
            fontSize: 28,
            fontWeight: 600,
            letterSpacing: "0.03em",
            lineHeight: 1.15,
            textShadow: "0 2px 10px rgba(0,0,0,0.92)",
          }}
        >
          {chunkWords.map((w, i) => {
            const isActive = i === localActive;
            return (
              <span
                key={`${chunkStart + i}-${w}`}
                style={{
                  color: isActive ? "#ffe48f" : "#fff9ec",
                  marginRight: i < chunkWords.length - 1 ? 9 : 0,
                  display: "inline-block",
                  textShadow: isActive
                    ? `0 0 18px ${highlightColor}cc, 0 2px 10px rgba(0,0,0,0.92)`
                    : "0 2px 10px rgba(0,0,0,0.92)",
                }}
              >
                {w}
              </span>
            );
          })}
        </div>
        <span style={{ color: "#fae090", fontSize: 10, opacity: 0.92 }}>✦</span>
      </div>
    </div>
  );
};

/**
 * Subtle glowing golden progress ("race") bar across the top inner frame.
 * Glides smoothly left -> right, touching the right end at the exact final frame.
 */
export const DivineProgressBar: React.FC<{ progress: number }> = ({ progress }) => {
  const clamped = Math.max(0, Math.min(1, progress));
  const barX = 44;
  const barW = 720 - 88; // 632px neatly inside the golden frame corners
  const tipX = barX + barW * clamped;

  return (
    <svg
      width={720}
      height={48}
      viewBox="0 0 720 48"
      style={{ position: "absolute", top: 0, left: 0, pointerEvents: "none" }}
    >
      <defs>
        <linearGradient id="divine-prog-grad" x1="0%" y1="0%" x2="100%" y2="0%">
          <stop offset="0%" stopColor="#d9a84a" stopOpacity="0.65" />
          <stop offset="70%" stopColor="#f7d982" stopOpacity="0.92" />
          <stop offset="100%" stopColor="#fff4cf" stopOpacity="1" />
        </linearGradient>
        <filter id="divine-prog-glow" x="-20%" y="-200%" width="140%" height="500%">
          <feGaussianBlur stdDeviation="2.5" result="blur" />
          <feMerge>
            <feMergeNode in="blur" />
            <feMergeNode in="SourceGraphic" />
          </feMerge>
        </filter>
      </defs>
      {/* Subtle track */}
      <line
        x1={barX}
        y1="38"
        x2={barX + barW}
        y2="38"
        stroke="#f2cf78"
        strokeWidth="2.5"
        strokeLinecap="round"
        opacity="0.18"
      />
      {/* Active golden progress fill */}
      {clamped > 0 ? (
        <>
          <line
            x1={barX}
            y1="38"
            x2={tipX}
            y2="38"
            stroke="url(#divine-prog-grad)"
            strokeWidth="3.2"
            strokeLinecap="round"
            filter="url(#divine-prog-glow)"
          />
          <circle cx={tipX} cy="38" r="4.2" fill="#fff6d6" opacity="0.95" filter="url(#divine-prog-glow)" />
        </>
      ) : null}
    </svg>
  );
};

/** Subtle peaceful illuminated golden inner border framing the entire Short. */
export const DivineFrameBorder: React.FC = () => (
  <svg
    width={720}
    height={1280}
    viewBox="0 0 720 1280"
    style={{ position: "absolute", inset: 0, pointerEvents: "none" }}
  >
    <rect
      x="18"
      y="18"
      width="684"
      height="1244"
      rx="26"
      fill="none"
      stroke="#f2cf78"
      strokeWidth="1.4"
      opacity="0.34"
    />
    <rect
      x="26"
      y="26"
      width="668"
      height="1228"
      rx="20"
      fill="none"
      stroke="#f2cf78"
      strokeWidth="0.7"
      opacity="0.18"
    />
    {/* Tiny serene lotus-diamond corner ornaments */}
    {[
      [26, 26],
      [694, 26],
      [26, 1254],
      [694, 1254],
    ].map(([cx, cy], i) => (
      <g key={i} transform={`translate(${cx}, ${cy})`}>
        <polygon points="0,-6 6,0 0,6 -6,0" fill="#f5d98a" opacity="0.58" />
        <circle cx="0" cy="0" r="1.8" fill="#fff6d8" opacity="0.8" />
      </g>
    ))}
  </svg>
);

/** Calm, sacred title card header (for opening hooks / Part badges). */
export const EpicTitleCard: React.FC<{ title: string; subtitle?: string; top?: string }> = ({
  title,
  subtitle,
  top = "5.5%",
}) => (
  <div
    style={{
      position: "absolute",
      top,
      left: 44,
      right: 44,
      textAlign: "center",
      pointerEvents: "none",
    }}
  >
    <div
      style={{
        color: "#fae5ae",
        fontFamily: "'Liberation Serif', Georgia, serif",
        fontSize: 40,
        fontWeight: 700,
        letterSpacing: "0.1em",
        textTransform: "uppercase",
        textShadow: "0 0 22px rgba(242,207,120,0.35), 0 4px 16px rgba(0,0,0,0.92)",
      }}
    >
      {title}
    </div>
    {subtitle ? (
      <div
        style={{
          marginTop: 8,
          display: "inline-flex",
          alignItems: "center",
          gap: 10,
          color: "#ecd5a2",
          fontFamily: "'Inter', system-ui, sans-serif",
          fontSize: 13.5,
          fontWeight: 600,
          letterSpacing: "0.28em",
          textTransform: "uppercase",
          textShadow: "0 2px 10px rgba(0,0,0,0.95)",
        }}
      >
        <span style={{ opacity: 0.7 }}>—</span>
        <span>{subtitle}</span>
        <span style={{ opacity: 0.7 }}>—</span>
      </div>
    ) : null}
  </div>
);
