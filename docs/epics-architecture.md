# mayaChaya — Locked Single-Niche Architecture (`Untold Indian Epics`)

> **Locked Niche (#1):** *Untold Indian Epics* (Mahabharata · Ramayana · Puranas) — hidden curses, vows, "why did X happen?" mysteries, and family trees.
> **Locked Style:** Full-body, crisp ink-outlined **2D Indian paper-puppet (*Kathputli*)** storytelling — zero heavy war sequences, calm talking/gesturing characters with moving jointed hands, bold layered sets, emotional audio, and word-highlighted Shorts captions.

## Why This Architecture Works
Instead of re-inventing visuals per video or relying on end-stage reviews to catch ugly assets, **every part is approved once and locked inside `studio/src/epics/`**. Making a new Short is simply assembling approved pieces from a script JSON.

```
Story Script JSON (text + beat order + speaker + pose)
        │
        ├─► Audio Builder (Chatterbox Multilingual CPU, off-root)
        │     ├─► Line-by-line WAV synthesis (cached)
        │     ├─► Real listening check via read_file (catches clipped/wrong words)
        │     ├─► Mix with Public Domain solo bass bansuri BGM (-16 LUFS / -1.5 dBTP)
        │     └─► Exact frame timing JSON (startFrame, spokenEndFrame, endFrame)
        │
        ├─► Locked Asset Shelf (studio/src/epics/)
        │     ├─► PuppetFigure.tsx   (full-body jointed arms/legs, pin dots, poses)
        │     ├─► Sets (PalaceSet.tsx, + approved Set #2 peaks, Set #3 river night)
        │     ├─► Props & Flows      (bow, mace, ring, lamp, aura, arrow arc, tree lines)
        │     └─► ShortsCaptions.tsx (bold word-highlighted mobile subtitles + title cards)
        │
        └─► Remotion Render (720×1280 @ 30fps, H.264 + 48kHz AAC)
              └─► Final MP4 + direct audio/visual verification via read_file
```

## The Only 5 Building Blocks (Generalized *Only* for This Niche)
1. **Puppets (`PuppetFigure.tsx`):** Recurring cast of 8–10 approved full-body jointed puppets (`rest`, `speak`, `hold_staff`, `hold_bow`, `namaste`). Swap only identity tokens (skin, dhoti, sash, crown, mark, prop).
2. **Sets (`PalaceSet.tsx`, etc.):** 5–6 reusable rich flat-illustrated stages (`palace_arch_night`, `mountain_sunburst`, `river_night`, `forest_hermitage`, `royal_court`, `dusk_field`).
3. **Props & Weapons:** Bow, quiver, mace/staff, crown, ring, scroll, floor diya, throne, chariot wheel.
4. **Simple Flows:** Moving jointed arm/hand gestures, breathing/head tilt, glowing curse/blessing ring, **arrow/energy arc**, and **family-tree connector lines**.
5. **Voice + BGM + Subtitles:** Chatterbox Multilingual (`audio_prompt_path` cloned voice, local off-root) + **Public Domain solo bass bansuri** (`bansuri-e-bass-pd.ogg`) + bold **word-highlighted** Shorts subtitles.

## Build Order (One Approved Piece at a Time)
1. **Approve Asset Shelf v1:** [EpicShelfPreview](../studio/src/epics/EpicShelfPreview.tsx) (3 puppets + `palace_arch_night` set).
2. **Add Sets #2 & #3** (`mountain_sunburst`, `river_night`) + **bold word-highlighted Shorts captions**.
3. **Build 1 repeatable 45s Short generator** driven by a simple story JSON.
