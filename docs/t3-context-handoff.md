# T3 Context Handoff (Cloud VM Execution Log)

Tracks explicit commands, installs, renders, artifacts, and status executed in this authorized Cloud VM (`/home/antigravity/SuryaJanardhan/mayaChaya`) so another agent or T3 session can resume cleanly.

## Environment Snapshot (2026-12-23)
- **Workspace:** `/home/antigravity/SuryaJanardhan/mayaChaya` (`origin/main`)
- **Disk / RAM / CPU:** `85G` free on `/` (`98G` total), `15Gi` RAM, `4` vCPU
- **Preinstalled:** `node v22.23.5`, `Python 3.12.16`
- **Git policy:** Commit & push every meaningful change to `origin/main` (media, `node_modules`, credentials excluded via `.gitignore`).

## Completed Actions & Commands

### 1. Git Policy Persisted (`430f6ca`)
- Updated `AGENTS.md` and `docs/HANDOFF.md` to commit and push meaningful changes to `origin/main`.

### 2. Sheet 2 Catalog Generated (`d1edc39`, IDs `51–100`)
- Authored [generate_scripts_50_v2.py](../studio/scripts/generate_scripts_50_v2.py) (`0` title overlap with `scripts_50.json`; `17` Ramayana, `19` Mahabharata, `14` Puranas; 5-beat flow).
- Command: `python3 studio/scripts/generate_scripts_50_v2.py`
- Outputs: [scripts_50_v2.json](../studio/src/epics/catalog/scripts_50_v2.json), [epics-50-scripts-v2.md](epics-50-scripts-v2.md).

### 3. VM Dependencies Installed
- System/Python:
  ```bash
  sudo apt-get update -qq && sudo apt-get install -y -qq ffmpeg libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libxkbcommon0 libxcomposite1 libxdamage1 libxfixes3 libxrandr2 libgbm1 libasound2t64 libpango-1.0-0 libcairo2
  python3 -m pip install -q edge-tts numpy
  ```
  Observed: `ffmpeg 6.1.1-3ubuntu5`.
- Remotion standalone epics scaffold (`studio/package.json`, `studio/tsconfig.json`, `studio/src/epics-entry.tsx` avoiding missing legacy imports in `studio/src/Root.tsx`):
  ```bash
  npm install --no-audit --no-fund && npx tsc --noEmit
  ```
  Observed: `added 242 packages`, `tsc --noEmit` exit `0`.

### 4. Review Short `#51` Rendered (*The Golden Bow No One Could Lift*)
- Added VM-portable audio builder [build_epic_story_vm.py](../studio/scripts/build_epic_story_vm.py) (`edge-tts` `en-IN-PrabhatNeural` + original synthesized tanpura/Raga Bhupali ambient bed; Chatterbox + `bansuri-e-bass-pd.ogg` are not in this VM).
- Commands:
  ```bash
  python3 studio/scripts/build_epic_story_vm.py studio/src/epics/stories/spec_51_golden_bow.json
  npx remotion render src/epics-entry.tsx EpicShortDynamic out/epic-short-51-golden-bow.mp4 --props=/tmp/props_51.json --crf=16 --concurrency=4 --is-production=false
  ffmpeg -v error -xerror -i studio/out/epic-short-51-golden-bow.mp4 -f null -
  ffmpeg -y -v error -i studio/out/epic-short-51-golden-bow.mp4 -vf "fps=4/34,scale=360:-1,tile=2x2" -frames:v 1 studio/out/epic-short-51-golden-bow-sheet.png
  ```
- Observed output (stored in VM, Git-ignored):
  - `studio/out/epic-short-51-golden-bow.mp4`: `13,853,536` bytes (`13.2 MiB`), `1080×1920`, `30 fps`, `1,034` H.264 frames, `48 kHz` stereo AAC (`1,616` frames), `34.467s`, `DECODE_OK`.
  - Audio (`studio/public/assets/epic-short-51-golden-bow.mp3`): `827,757` bytes, `LRA: 2.0 LU`, `Peak: -2.7 dBFS`.
  - Contact sheet: `studio/out/epic-short-51-golden-bow-sheet.png` (visual check: clean `royal_blue_archer`/`woman_grace`/`sage_elder` rigs & subtitles; minor polish note: `b1` subtitle `"NO ONE COULD LIFT"` touches top curve of the `palace_arch_night` moon window).
  - Updated `#51` in [scripts_50_v2.json](../studio/src/epics/catalog/scripts_50_v2.json) → `review_status: "pending_review"`.

## Pending / Next Steps
- **Owner review** of `#51` (`studio/out/epic-short-51-golden-bow.mp4`).
- Note minor polish for batch run: nudge `EpicTitleCard` slightly upward on `palace_arch_night` (or shift moon window down) to clear the subtitle.
- On owner greenlight: batch-generate remaining `49` Shorts (`#52–#100`) on this VM.
- When owner provides Supabase URL/bucket/key: upload rendered MP4s to the new bucket.
