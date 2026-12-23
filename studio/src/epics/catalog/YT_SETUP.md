# mayaChaya — Daily 5× YouTube Shorts Autopilot Setup

Zero-paid, **zero-copyright-strike** automation pipeline that picks one `"not_posted"` script from `scripts_50.json`, builds & Gatekeeper-checks the `1080×1920` HD Short locally, uploads it to YouTube Shorts, updates the catalog with the live link, and pushes a notification to your phone.

## 1. Why You Won't Get Copyright Strikes
- **Visuals:** 100% original in-house SVG/React *Kathputli* geometry (`studio/src/epics/`). Zero AI-scraped stills or third-party clips.
- **Music:** Verified **Public Domain** solo bass bansuri (`bansuri-e-bass-pd.ogg`). `yt_upload.py` hard-blocks upload if `build_epic_story.py` ever switches to an unapproved track.
- **Voice:** Local **MIT** Chatterbox Multilingual CPU narration (zero unauthorized celebrity voice scraping).
- **Description disclosure:** Auto-appends original-content + Public Domain music provenance on every upload.

## 2. One-Time Keys Setup (When Ready)
1. **YouTube Data API v3 (free quota):**
   - Google Cloud Console → create project → enable **YouTube Data API v3**.
   - Credentials → create **OAuth 2.0 Client ID** (**Desktop app**) → download JSON.
   - Save outside Git:
     ```bash
     mkdir -p ~/.config/mayachaya
     cp ~/Downloads/client_secrets*.json ~/.config/mayachaya/client_secrets.json
     cp studio/scripts/mayachaya.env.example ~/.config/mayachaya/env
     pip install --user google-api-python-client google-auth-oauthlib google-auth-httplib2
     ```
   - First upload opens one local browser login and caches `~/.config/mayachaya/token.json` for automatic unattended refreshes.
2. **Free Mobile Push Notifications (`ntfy.sh`):**
   - Install free **ntfy** app on Android/iOS.
   - Pick a long random private topic name, put it in `~/.config/mayachaya/env` (`NTFY_TOPIC=...`), and subscribe to the same topic on your phone.

## 3. Schedule (Daily 5× When System Is Awake)
- Active T3 cron (`IsDaemon: true`): **`0 8,11,14,18,21 * * *`** (**8 AM, 11 AM, 2 PM, 6 PM, 9 PM**).
- Each trigger delivers the autopilot prompt in `studio/src/epics/catalog/AUTOPILOT_PROMPT.md` to this conversation.
- **Dry-run test anytime:**
  ```bash
  python3 studio/scripts/yt_upload.py --script-id 02 --video studio/out/epic-short-08-rama-hanuman-60s.mp4 --dry-run
  python3 studio/scripts/notify_mobile.py --title "Test" --message "mayaChaya ping" --url "https://youtube.com" --dry-run
  ```
- Every posted Short updates `status: "posted"`, `youtube_id`, `youtube_url`, `posted_at`, and `local_render` in `studio/src/epics/catalog/scripts_50.json` and `scripts_50.md`.
