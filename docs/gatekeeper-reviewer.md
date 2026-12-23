# Mandatory Gatekeeper Reviewer (Single Strong Critic)

> **Hard Rule:** NO video output may be delivered to the user as "final" or "ready to watch" until a single independent **Gatekeeper Reviewer** subagent audits the actual rendered stills/contact sheet, screenplay/dialogue JSON, character code, and audio metrics—and returns **`PASS`**. Any single hard-fail criterion triggers **`REJECT`**, blocking delivery until fixed and re-audited.

## Scoring Rubric (All Must Pass — Any Failure = `REJECT`)

1. **Face ↔ Body Anatomy & Cohesion *(HARD REJECT if broken)***
   - Head, jaw, neck, shoulders, collar, torso, and arms must read as **one unified human (or intentionally coherent stylized) silhouette**—never a floating/oversized head on a thin stalk neck or pasted noodle arms.
   - Consistent head-to-shoulder ratio (`~1:2.2` to `1:2.6` shoulder width vs head width).
   - Neck width, shading, and line weight match both the jaw above and the collarbone/trapezius below.
   - Hands, fingers, grips, and props attach cleanly with zero floating, clipping, or broken joints.

2. **Two-Person Conversation & Eyelines *(HARD REJECT if broken)***
   - Characters look **toward each other** across the cut (consistent 180° axis and opposing sightlines).
   - Frame distance and head sizes match across shot/reverse-shot cuts.
   - Natural emotional progression between beats (not identical blank stares).

3. **Motion & Acting**
   - Every visible motion serves the beat (breathing, weight shift, turn, reach, prop action, cloth/wind).
   - Speaking animation matches actual voice timing (`spokenEnd`), never flapping during silence.
   - No dead frozen holds where narration describes physical action.

4. **Environment & Visual Presence**
   - Cohesive foreground, midground, and atmospheric depth (not characters pasted flat behind an empty bar/rail).
   - Unified lighting direction across face, body, props, and backdrop (rim light matches sun/sky).
   - Clean palette, grain/texture, and safe margins (no unintentional face/prop edge cropping).

5. **Written Story, Dialogue & Proper Landing**
   - Opening hook lands in the first 3 seconds.
   - Dialogue sounds spoken and emotionally grounded (conflict, stakes, turn, payoff—not generic exposition).
   - Ending lands visually **and** aurally (consequence + breath/silence).
   - Subtitle phrases are concise, readable on mobile, and never spoil or lag the beat.

6. **Audio, Mix & Pacing**
   - Voice fits window cleanly (minimal/no `atempo` distortion), clear EQ/separation from score.
   - Loudness & true peak verified (`ebur128`), intentional silences verified (`silencedetect`).
   - Honesty check: explicitly state if audio was **not** auditioned by ear.

## Required Verdict Format
- **Status:** `PASS` or `REJECT` (one word, top line)
- **Blocking Defects:** numbered list with exact frame/line/timestamp
- **Dimension Grades:** 1-line `PASS` / `FAIL` for each of the 6 categories above
- **Concrete Fix Order:** prioritized list to reach `PASS` on the next render
