# mayaChaya Studio — Untold Indian Epics (2D Kathputli Shorts Engine)

A `$0`, **copyright-safe**, local-first automated video studio that turns **Indian mythology** (*Ramayana · Mahabharata · Puranas*) into **1080×1920 CRF-16 HD YouTube Shorts** — built from **pure editable SVG/React geometry** (zero AI-generated image plates or scraped video clips).

---

## How the System Works (Untraditional Code-First Pipeline)

```text
50-Script Catalog (JSON)
   │  (hook, catch, simple everyday dialogues, required generalized chars, set)
   ▼
Audio Builder (`scripts/build_epic_story.py` / `scripts/batch_generate_50.py`)
   │  • Local MIT Chatterbox Multilingual CPU narration (natural sentence pauses)
   │  • Public Domain solo bass bansuri BGM (`volume=0.38`, mid-carved, -15.5 LUFS)
   │  • Emits exact frame timing JSON (`startFrame`, `spokenEndFrame`, `endFrame`)
   ▼
Remotion Seamless Film Engine (`src/epics/EpicShortEngine.tsx`)
   │  • 26-frame smoothstep cross-dissolves (no jump cuts)
   │  • Continuous slow camera push-in (`1.0 → 1.055`) + floating golden dust motes
   │  • Action-matched puppet animation (`lower_bow`, `raise_bow`, `bow_deep`, `tremble_grief`, `avatara_rise`, `heartGlow`)
   │  • Single-line frosted-gold divine pill subtitles + golden frame border + top progress bar
   │  • Supersampled 1.5× → `1080×1920` H.264 CRF-16 HD MP4
   ▼
Quality & Copyright Gates
   │  1. Automated `ffmpeg -v error -xerror` decode check
   │  2. Independent Gatekeeper review (contact sheet + direct audio listening)
   │  3. Mandatory Owner Approval Gate (`review_status == "approved"` before ANY upload)
   │  4. Hard Copyright Gate in `yt_upload.py` (blocks unapproved non-PD BGM)
   ▼
YouTube Data API v3 Upload (`scripts/yt_upload.py`) + Mobile Push (`scripts/notify_mobile.py`)
   └─ Writes live `youtube_url`, `youtube_id`, `posted_at`, and `status: "posted"` back to `scripts_50.json`
```

---

## Generalized Asset Shelf v2 (`src/epics/PuppetFigure.tsx`)

All stories reuse the same clean ink-outlined *Kathputli* rigs (zero story-specific hardcoding):
- **`divine_blue`** — Divine guide (Krishna / Shiva stylized, **peacock plume**, no bow)
- **`royal_blue_archer`** — Noble blue archer (Rama, **zero plume**, crimson sash, bow & quiver)
- **`woman_grace`** (`sita_grace` alias) — Feminine saree rig (Sita / Draupadi / Parvati / Yashoda — tapered silk blouse, saree pallu, flowing hair, jhumka earrings, eyelashes, bindi)
- **`lakshmana_guard`** — Forest-teal guard archer (Lakshmana, bow & quiver)
- **`guardian_gold`** — Golden guardian (Hanuman, mace & curved tail, `heartGlow` open-heart devotion reveal)
- **`prince_tan`** — Royal warrior/king (Arjuna / Karna / Yudhishthira / Bhima)
- **`sage_elder`** — Elder sage/teacher (Drona / Bhishma / Vidura)

Sets: `palace_arch_night`, `mountain_sunburst`, `river_night` (`src/epics/PalaceSet.tsx`, `src/epics/EpicSets.tsx`).

---

## Key Files

| Path | Purpose |
| --- | --- |
| `src/epics/catalog/scripts_50.json` | Master 50-script catalog & post-status tracker (`not_posted` / `posted`, `youtube_url`, `review_status`) |
| `src/epics/catalog/scripts_50.md` | Human-readable tracker table |
| `src/epics/catalog/AUTOPILOT_PROMPT.md` | Reusable agent autopilot prompt |
| `src/epics/catalog/YT_SETUP.md` | One-time OAuth + `ntfy.sh` mobile notification setup |
| `scripts/batch_generate_50.py` | Resumable single-model-load batch producer for all 50 local HD Shorts |
| `scripts/build_epic_story.py` | CLI audio + exact frame timing builder (sentence pauses + PD bansuri) |
| `scripts/yt_upload.py` | Official YouTube Data API v3 uploader with hard copyright gate & `--dry-run` |
| `scripts/notify_mobile.py` | Free `ntfy.sh` mobile push notifier |
| `scripts/run_daily_autopilot.sh` | Local Linux cron runner (daily 5×, `flock`-locked, **currently paused** in crontab) |
| `scripts/mayachaya.env.example` | Environment template (copy to `~/.config/mayachaya/env`, never commit secrets) |

---

## Quick Commands

```bash
# Typecheck
npx tsc --noEmit

# Resume generating remaining local HD Shorts (skips already-rendered MP4s)
python3 scripts/batch_generate_50.py

# Dry-run test YouTube uploader & copyright gate
python3 scripts/yt_upload.py --script-id 01 --video out/epic-short-01.mp4 --dry-run

# Test mobile push notification
python3 scripts/notify_mobile.py --title "mayaChaya Test" --message "Ping" --dry-run
```

## Setup Keys (Outside Git)

Keep credentials strictly outside the repository in `~/.config/mayachaya/`:
1. Place Google Cloud YouTube Data API v3 Desktop OAuth JSON at `~/.config/mayachaya/client_secrets.json`.
2. Copy `scripts/mayachaya.env.example` → `~/.config/mayachaya/env` and set your private `NTFY_TOPIC`.
3. Install client libs once: `pip install --user google-api-python-client google-auth-oauthlib google-auth-httplib2`.
4. Uncomment the `# PAUSED:` line in `crontab -e` whenever ready to resume daily 5× checks.
