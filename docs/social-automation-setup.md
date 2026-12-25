# mayaChaya — YouTube + Instagram Automation & Analytics Setup

## Current Status
- **Built & pushed:** 100 per-video manifests (`studio/posts/001.json`..`100.json`), unified publisher (`studio/scripts/publish_social.py`), math-only analytics collector (`studio/scripts/collect_analytics.py`), single-file dashboard (`docs/index.html`), and 3 GitHub Actions workflows.
- **Not connected yet:** YouTube OAuth secrets, Instagram Graph API token, and Supabase public URLs. Workflows safely dry-run until you add the secrets below.

## GitHub Repository Secrets (`Settings → Secrets and variables → Actions`)

| Secret | Platform | Purpose |
| --- | --- | --- |
| `YT_CLIENT_ID` | YouTube Data API v3 | OAuth2 Desktop client ID |
| `YT_CLIENT_SECRET` | YouTube Data API v3 | OAuth2 Desktop client secret |
| `YT_REFRESH_TOKEN` | YouTube Data API v3 | Long-lived refresh token (`youtube.upload` scope) |
| `YT_API_KEY` | YouTube Data API v3 | Read-only stats for analytics |
| `YT_CHANNEL_ID` | YouTube Data API v3 | Your channel ID (`UC...`) |
| `IG_USER_ID` | Meta Graph API v21.0 | Instagram Business/Creator user ID |
| `IG_ACCESS_TOKEN` | Meta Graph API v21.0 | Long-lived token (`instagram_content_publish`, `instagram_manage_insights`, `pages_read_engagement`) |
| `SUPABASE_URL` | Supabase Storage | Project URL (`https://<ref>.supabase.co`) |
| `SUPABASE_SERVICE_ROLE_KEY` | Supabase Storage | Optional (only if buckets are private) |

## Enable Live GitHub Pages Dashboard
1. Repo **Settings → Pages → Build and deployment → Source: `GitHub Actions`**.
2. Run **Deploy Analytics Dashboard** workflow once (or push to `docs/`).
3. Live URL: `https://suryajanardhan.github.io/mayaChaya/` (serves [docs/index.html](index.html) + [docs/analytics/data.json](analytics/data.json)).

## Schedule (IST)
- **Publish Reels (3× daily):** `8:00 AM`, `2:00 PM`, `8:00 PM IST` (`30 2,8,14 * * *` UTC)
- **Collect Analytics (daily):** `11:30 PM IST` (`0 18 * * *` UTC)

## Activating Posts
1. Upload MP4s to Supabase Storage (Sheet 1 → `mayachaya-sheet1`, Sheet 2 → `mayachaya-sheet2`).
2. Set `storage.video_url` (or `SUPABASE_URL` for public buckets) and `"ready_to_post": true` in `studio/posts/<id>.json`.
