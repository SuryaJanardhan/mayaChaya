# Next-Agent Handoff — mayaChaya Sheet 2 (`#51–#100`) & Supporting Docs

Complete, secret-free context pack for any agent resuming **mayaChaya** (`https://github.com/SuryaJanardhan/mayaChaya`, branch `main`).

## 1. Current State Snapshot (2026-12-29)
- **Git HEAD:** `8caa891` (includes caption fix `e9dc640` and visual engine upgrade `204c393`)
- **Sheet 1 (`001–050`):**
  - Catalog: [scripts_50.json](../studio/src/epics/catalog/scripts_50.json), [epics-50-scripts.md](epics-50-scripts.md)
  - Storage: private Supabase bucket `mayachaya-shorts` (mapped with hashed paths `untold-indian-epics/v1/<object>`)
  - Manifests: `studio/posts/001.json`..`050.json` (`ready_to_post: true`)
- **Sheet 2 (`051–100`):**
  - Catalog: [scripts_50_v2.json](../studio/src/epics/catalog/scripts_50_v2.json), [epics-50-scripts-v2.md](epics-50-scripts-v2.md) (`50` unique stories, `0` title overlap with Sheet 1)
  - Renders (Cloud VM): `/home/antigravity/SuryaJanardhan/mayaChaya/studio/out/epic-short-{51..100}.mp4` (`1080×1920`, `30 fps`, CRF-16 HD, Chatterbox Multilingual CPU + layout v2, `ffmpeg -xerror` verified, `459.01 MiB` total)
  - Storage: private Supabase bucket `mayachaya-shorts-s2` (`public=False`, **`50/50`** uploaded, `MISSING=[]`)
  - Manifests: `studio/posts/051.json`..`100.json` (`ready_to_post: true`, `storage.bucket="mayachaya-shorts-s2"`, `storage.object_path="epic-short-<id>.mp4"`)
  - **Sheet 1-parity rebuild COMPLETE (2026-12-30):** `ALL_DONE rendered=50/50 uploaded=50/50` via [rebuild_sheet2_s1_audio.py](../studio/scripts/rebuild_sheet2_s1_audio.py) — exact Sheet 1 voice (`dreams-base-ref-24k.wav`), real PD bansuri (`bansuri-e-bass-pd.ogg`), caption fix `e9dc640`, `#51` title fixed to `THE GOLDEN BOW`, all overwritten in `mayachaya-shorts-s2` (`supa=200`). Sample `#51`: `30.38s` (`12.06 MiB`).

## 2. Live URLs & Hosting
- **GitHub Pages dashboard:** `https://suryajanardhan.github.io/mayaChaya/` (`docs/index.html` + `docs/analytics/data.json`)
- **Cloud Run Starter Tier (`pure-stream-86t0w`, `us-east1`, no billing):**
  - Custom URL: `https://mayachaya.cloud.run`
  - Default URL: `https://mayachaya-665319984158.us-east1.run.app`
  - Source: `deploy/cloudrun/` (`server.py`, `Procfile`, `.gcloudignore`, staged `index.html` & `analytics/data.json`). Note: static read-only dashboard; no Firebase Auth / Google Sign-In.

## 3. Core Visual & Audio Pipeline (`studio/`)
- **Standalone Remotion entry:** [epics-entry.tsx](../studio/src/epics-entry.tsx) (`EpicShortDynamic` — avoids missing legacy imports in `studio/src/Root.tsx`).
- **Engine:** [EpicShortEngine.tsx](../studio/src/epics/EpicShortEngine.tsx)
  - Supports 6 sets: `palace_arch_night` ([PalaceSet.tsx](../studio/src/epics/PalaceSet.tsx)), `mountain_sunburst`, `river_night`, `forest_ashram`, `battlefield_dusk`, `ocean_shore` ([EpicSets.tsx](../studio/src/epics/EpicSets.tsx)).
  - Optional per-beat `camera` (`zoom`, `originX`, `originY`, `panX`, `panY`) and `vfx` ([EpicVfx.tsx](../studio/src/epics/EpicVfx.tsx): `petals`, `sparks`, `embers`, `rain`, `lightning`, `rays`, `glow_burst`, `bow_snap` + shake) — **100% backwards-compatible**.
  - Captions: [ShortsCaptions.tsx](../studio/src/epics/ShortsCaptions.tsx) (`e9dc640` hides subtitle pill when `activeIndex < 0`).
  - Puppets: [PuppetFigure.tsx](../studio/src/epics/PuppetFigure.tsx) (`divine_blue`, `royal_blue_archer`, `woman_grace`, `lakshmana_guard`, `guardian_gold`, `prince_tan`, `sage_elder`).
- **Audio:** Chatterbox Multilingual CPU installed at `/home/antigravity/mayachaya-tools/chatterbox/venv` (`HF_HOME=.../hf-cache`). Per-sentence WAV caches: `/home/antigravity/mayachaya-tools/chatterbox/lines-epic-short-<id>/`. Original synthesized ambient tanpura/flute bed via [build_epic_story_vm.py](../studio/scripts/build_epic_story_vm.py).

## 4. Editable Sources & Single-Video Editing
Every Short `#51–#100` has Git-tracked editable specs:
- `studio/src/epics/stories/spec_<id>_auto.json` (beats, text, set, puppets, poses, optional `camera`/`vfx`)
- `studio/src/epics/stories/epic-short-<id>.json` (compiled frame-timing manifest)

Re-render **one** video without touching the other 49 via [edit_short.py](../studio/scripts/edit_short.py):
```bash
# Visual-only edit (0 TTS rerun)
python3 studio/scripts/edit_short.py 55 --visual-only

# Single-beat text edit (reuses all other cached WAVs)
/home/antigravity/mayachaya-tools/chatterbox/venv/bin/python studio/scripts/edit_short.py 55 --regen-beat b3

# Full single-video rebuild
/home/antigravity/mayachaya-tools/chatterbox/venv/bin/python studio/scripts/edit_short.py 55 --regen-all
```

## 5. Social Publishing & Math-Only Analytics (GitHub Actions)
- **Workflows:**
  - [publish-reels.yml](../.github/workflows/publish-reels.yml) — 3× daily (`8:00 AM, 2:00 PM, 8:00 PM IST` / `30 2,8,14 * * *` UTC)
  - [collect-analytics.yml](../.github/workflows/collect-analytics.yml) — daily (`11:30 PM IST` / `0 18 * * *` UTC)
  - [deploy-pages.yml](../.github/workflows/deploy-pages.yml) — deploys `docs/` to GitHub Pages
- **Scripts:**
  - [build_post_manifests_100.py](../studio/scripts/build_post_manifests_100.py) — builds `studio/posts/001.json..100.json`
  - [publish_social.py](../studio/scripts/publish_social.py) — YT Data API v3 + Meta Graph API v21.0; supports Supabase signed URLs for private buckets
  - [collect_analytics.py](../studio/scripts/collect_analytics.py) — pure math daily/weekly/monthly deltas → [data.json](analytics/data.json)
- **Setup guide:** [social-automation-setup.md](social-automation-setup.md)

## 6. Pending Items / Blockers
- **Separate YT channel decision (2026-12-26):** `mayaChaya` and `Dreams` must use **separate YouTube channels** (do NOT reuse `Dreams` YT tokens).
- **Missing GitHub Actions secrets:** `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`, `YT_API_KEY`, `YT_CHANNEL_ID`, `IG_USER_ID`, `IG_ACCESS_TOKEN`. (`SUPABASE_URL` & `SUPABASE_SERVICE_ROLE_KEY` are already configured in GitHub Actions.)
- **Re-render completion check:** Verify `studio/out/rerender_51_100.log` finishes with `RERENDER_AND_UPLOAD_DONE 50/50`.
- **Security hygiene:** Rotate Supabase service role key once convenient (it was pasted in chat during VM upload).
- **Note on `edit_short.py` side effect:** Running `edit_short.py` sets `review_status: "pending_review"` in `scripts_50_v2.json`. Leave `studio/posts/051..100.json` `ready_to_post: true` unchanged unless owner wants a pause.

## 7. Supporting Documentation Index
- [AGENTS.md](../AGENTS.md) — workspace & commit-and-push rules
- [HANDOFF.md](HANDOFF.md) — chronological master handoff log
- [t3-context-handoff.md](t3-context-handoff.md) — exact Cloud VM commands & observed metrics
- [epics-architecture.md](epics-architecture.md) — locked 2D Kathputli single-niche architecture
- [epics-50-scripts.md](epics-50-scripts.md) / [epics-50-scripts-v2.md](epics-50-scripts-v2.md) — Sheet 1 & Sheet 2 script trackers
- [social-automation-setup.md](social-automation-setup.md) — GitHub Secrets & Pages setup
- [gatekeeper-reviewer.md](gatekeeper-reviewer.md) — 6-dimension visual/audio QA rubric
