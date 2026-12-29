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

### 5. Title Fix & Batch Runner Added (Chatterbox Installing)
- Owner approved [review_51.md](../../review_51.md) (`#51` preview MP4 + contact sheet copied to artifacts dir).
- Fixed `EpicTitleCard` default `top` (`9%` → `5.5%`) in [ShortsCaptions.tsx](../studio/src/epics/ShortsCaptions.tsx) to clear `palace_arch_night` moon window.
- Added resumable [batch_generate_50_v2.py](../studio/scripts/batch_generate_50_v2.py) (`--engine chatterbox|edge`, auto-spec, `1080×1920` CRF-16 HD, `ffmpeg -xerror` verify, 2×2 sheet, updates `scripts_50_v2.json`).
- Installing **Chatterbox Multilingual CPU** in `/home/antigravity/mayachaya-tools/chatterbox/venv` (`HF_HOME=/home/antigravity/mayachaya-tools/chatterbox/hf-cache`).

### 6. Visual Quality & Layout Upgrade Verified (`v2_layout_check.png`)
- [PalaceSet.tsx](../studio/src/epics/PalaceSet.tsx): lowered crescent moon window (`translate(0, 32)`), widened golden archway (`138..582`), added curtain gold trim, royal crimson carpet runner with gold lines, warm diya floor pools, and plinth hairline.
- [EpicSets.tsx](../studio/src/epics/EpicSets.tsx): added warm dawn horizon glow and subtle ground hairline on `MountainSunburstSet`.
- [EpicShortEngine.tsx](../studio/src/epics/EpicShortEngine.tsx): added soft contact shadows beneath every puppet, `1.12×` heroic mobile framing scale, top/bottom legibility scrims, and moved `EpicTitleCard` to `top="4.8%"` (cleanly above moon window).
- [batch_generate_50_v2.py](../studio/scripts/batch_generate_50_v2.py): centered 2-char/3-char puppet slots (`(245, 475)` / `(175, 360, 545)`).
- Verified: `npx tsc --noEmit` exit `0`; rendered `out/v2_b1.png` (`f=45`), `out/v2_b4.png` (`f=660`), combined `out/v2_layout_check.png` (`330K`, inspected visually — zero overlap, balanced framing).

### 7. Chatterbox Multilingual CPU Installed & `#51` Verified
- Installed in `/home/antigravity/mayachaya-tools/chatterbox/venv` (`torch 2.6.0+cu124`, `chatterbox-tts`, `HF_HOME=.../hf-cache`).
- Lazy-imported `edge_tts` in [build_epic_story_vm.py](../studio/scripts/build_epic_story_vm.py) (`f5eacf1`).
- Rendered `#51` with Chatterbox + layout v2: `studio/out/epic-short-51.mp4` (`14,467,647` bytes, `1080×1920`, `30 fps`, `1,044` f, `34.80s`, `DECODE_OK`, `LRA 4.3 LU`, peak `-1.7 dBFS`, `373.9s` cold).
- Contact sheet check caught mid-word title slice (`[:26]` → `COUL`); fixed to clean word-boundary wrapping in [batch_generate_50_v2.py](../studio/scripts/batch_generate_50_v2.py).

### 8. Batch Progress (`17/50` Done: `#51–#67`) & Retry Fix
- Rendered & verified `17/50` (`#51–#67`) in `studio/out/epic-short-*.mp4`.
- `#68` hit a transient `30000ms` headless browser timeout during Remotion setup; added `--timeout=90000` + 2-attempt retry in [batch_generate_50_v2.py](../studio/scripts/batch_generate_50_v2.py).
- Resuming remaining `33/50` (`#68–#100`) in background logging to `studio/out/batch_50_v2.log` (`#68` WAV cache reused).

### 9. Scene-Level Edit Workflow Added (`19/50` Done: `#51–#69`)
- Added [edit_short.py](../studio/scripts/edit_short.py) so any scene/beat of any Short can be edited later without touching the other 49:
  - Visual-only edit (`set`, `puppets`, `pose`, `title`, `auraAtX`): `python3 studio/scripts/edit_short.py <id> --visual-only` (0 TTS regenerated).
  - One-beat dialogue edit: `.../venv/bin/python studio/scripts/edit_short.py <id> --regen-beat b3` (keeps all other cached WAVs).
  - Full single-video rebuild: `.../venv/bin/python studio/scripts/edit_short.py <id> --regen-all`.
- Editable sources stay tracked in Git (`studio/src/epics/stories/spec_<id>_auto.json` + `epic-short-<id>.json`); per-sentence WAV caches stay in `/home/antigravity/mayachaya-tools/chatterbox/lines-epic-short-<id>/`.
- Batch status: **`50/50` COMPLETE** (`#51–#100`, `0` missing, `509M` in `studio/out/`, all `ffmpeg -xerror` verified).

### 10. GitHub Actions YT+IG Automation (3× Daily) & Static Analytics Dashboard
- Added [build_post_manifests_100.py](../studio/scripts/build_post_manifests_100.py) → generated **`100`** per-video JSON manifests (`studio/posts/001.json`..`100.json`) with varied human-like YT/IG captions, descriptions, hashtags, Supabase slots, and publish state tracking.
- Added [publish_social.py](../studio/scripts/publish_social.py) (YT Data API v3 + Meta Graph API v21.0, safe dry-run without secrets) & [collect_analytics.py](../studio/scripts/collect_analytics.py) (math-only daily/weekly/monthly deltas → [data.json](analytics/data.json), `mode: "awaiting_keys"`, zero fake metrics).
- Added 3 workflows: [publish-reels.yml](../.github/workflows/publish-reels.yml) (`30 2,8,14 * * *` UTC = 8 AM, 2 PM, 8 PM IST), [collect-analytics.yml](../.github/workflows/collect-analytics.yml) (`0 18 * * *` UTC = 11:30 PM IST), [deploy-pages.yml](../.github/workflows/deploy-pages.yml).
- Added single-file dashboard [index.html](index.html) (works locally & live on GitHub Pages) + [social-automation-setup.md](social-automation-setup.md).
- Verified: `py_compile` PASS, `publish_social.py --post-id 051 --dry-run` → `DRY_RUN_OK`, `collect_analytics.py` → `100` manifests, `59` local renders ready, `mode=awaiting_keys`.

### 11. Visual Engine Upgrade for Future Renders (`EpicVfx`, 3 New Sets, Per-Beat Camera)
- Existing 50 rendered MP4s in `studio/out/` left **completely untouched**.
- Added [EpicVfx.tsx](../studio/src/epics/EpicVfx.tsx) (deterministic `petals`, `sparks`, `embers`, `rain`, `lightning`, `rays`, `glow_burst`, `bow_snap` + `computeVfxShake`).
- Extended [EpicSets.tsx](../studio/src/epics/EpicSets.tsx) with 3 new reusable sets: `forest_ashram`, `battlefield_dusk`, `ocean_shore`.
- Extended [EpicShortEngine.tsx](../studio/src/epics/EpicShortEngine.tsx) with optional per-beat `camera` (`zoom`, `originX`, `originY`, `panX`, `panY`), `vfx`, impact shake, and new `EpicSetId` cases (100% backwards-compatible).
- Preserved `camera` & `vfx` passthrough in [edit_short.py](../studio/scripts/edit_short.py) and [batch_generate_50_v2.py](../studio/scripts/batch_generate_50_v2.py).
- Verified: `npx tsc --noEmit` + `py_compile` exit `0`.

### 12. Cloud Run Starter Tier Deployment (`mayachaya.cloud.run`)
- Provisioned Starter Tier project **`pure-stream-86t0w`** (no billing, canonical region `us-east1`). Synced `.firebaserc`.
- Added minimal zero-dependency server [deploy/cloudrun/server.py](../deploy/cloudrun/server.py), `Procfile`, `.gcloudignore`, and staged `index.html` + `analytics/data.json`.
- Deployed `mayachaya` (`revision mayachaya-00001-54t`, `100%` traffic, `Ready: True`):
  - Default URL: `https://mayachaya-665319984158.us-east1.run.app`
  - Custom URL: `https://mayachaya.cloud.run` (`✔` mapped)
- Firebase Auth: not configured (static read-only dashboard; no Google Sign-In in app).

### 13. Sheet 2 Uploaded to Supabase (`mayachaya-shorts-s2`, `50/50`)
- Verified private bucket `mayachaya-shorts-s2` (`public=False`).
- Uploaded all `50/50` MP4s (`epic-short-51.mp4`..`epic-short-100.mp4`, **`459.01 MiB`**, `failed=0`) from `studio/out/` on Cloud VM.
- Verified bucket listing: `BUCKET_COUNT=50 MATCHED=50/50 MISSING=[]`.
- Marked `studio/posts/051.json..100.json` → `"ready_to_post": true` (zero credentials stored in Git).

### 14. Next-Agent Handoff Pack & `#51–#100` Visual-Only Re-Render (`e9dc640`)
- Added [next-agent-handoff-sheet2.md](next-agent-handoff-sheet2.md) (secret-free full context & supporting docs index).
- Pulled `origin/main` (`8caa891`, includes `e9dc640` caption fix); verified `51` cached MP3s + `edit_short.py` compile OK.
- Started background job: `for i in $(seq 51 100); do python3 studio/scripts/edit_short.py "$i" --visual-only; ... x-upsert ...; done` → `studio/out/rerender_51_100.log`.

### 15. Sheet 1-Parity Full Rebuild of `#51–#100` Running
- Downloaded `dreams-base-ref-24k.wav` (`293,486` B) and `bansuri-e-bass-pd.ogg` (`694,377` B, `99.27s`) from private Supabase bucket `mayachaya-audio-ref` → `/home/antigravity/mayachaya-tools/audio-lib/`.
- Cancelled prior visual-only job (`task-506`). Fixed `#51` title clip in `spec_51_auto.json` (`THE GOLDEN BOW`).
- Added [rebuild_sheet2_s1_audio.py](../studio/scripts/rebuild_sheet2_s1_audio.py) implementing exact Sheet 1 Chatterbox params, runaway retry, `0.46s`/`0.78s`/`1.8s` pacing, looping real PD bansuri BGM, caption fix `e9dc640`, CRF-16 `1080×1920` render, `ffmpeg -xerror` verify, and Supabase `x-upsert` into `mayachaya-shorts-s2`.
- Running `#51–#100` in background → `studio/out/rebuild_s2_s1audio.log`.

## Pending / Next Steps
- Confirm `ALL_DONE rendered=50/50 uploaded=50/50` in `studio/out/rebuild_s2_s1audio.log` + sample `#51` duration.
- Add YT/IG secrets (`YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`, `YT_API_KEY`, `YT_CHANNEL_ID`, `IG_USER_ID`, `IG_ACCESS_TOKEN`) in GitHub Repo Settings per [social-automation-setup.md](social-automation-setup.md).
- Rotate the Supabase service role key whenever convenient (it was pasted in chat during upload).
