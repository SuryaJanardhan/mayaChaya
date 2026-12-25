#!/usr/bin/env python3
"""
Math-only social analytics collector for mayaChaya (YouTube Data API v3 + Meta Graph API v21.0).
Stores pure JSON snapshots in docs/analytics/data.json — served directly by docs/index.html on GitHub Pages.

Zero fake data: when API keys are missing, keeps real catalog/manifest counts and marks mode="awaiting_keys".
Computes deterministic math statistics:
- Daily report (latest snapshot vs previous day)
- Weekly report (last 7 days vs prior 7 days)
- Monthly report (last 30 days vs prior 30 days)
- Per-video views, likes, comments, engagement rate, and delta
"""
import datetime as dt
import json
import os
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
POSTS_DIR = ROOT / "studio/posts"
OUT_JSON = ROOT / "docs/analytics/data.json"
GRAPH_BASE = "https://graph.facebook.com/v21.0"


def today_utc() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")


def now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def http_json(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def pct_change(curr: float, prev: float) -> float | None:
    if prev == 0:
        return None if curr == 0 else 100.0
    return round(((curr - prev) / prev) * 100.0, 2)


def fetch_youtube_stats(video_ids: list[str]) -> tuple[int | None, dict[str, dict]]:
    api_key = os.getenv("YT_API_KEY")
    channel_id = os.getenv("YT_CHANNEL_ID")
    if not (api_key and channel_id):
        return None, {}

    ch_url = (
        "https://www.googleapis.com/youtube/v3/channels?"
        + urllib.parse.urlencode({"part": "statistics", "id": channel_id, "key": api_key})
    )
    ch = http_json(ch_url)
    subs = int(ch["items"][0]["statistics"].get("subscriberCount", 0)) if ch.get("items") else 0

    stats_by_vid: dict[str, dict] = {}
    for i in range(0, len(video_ids), 50):
        chunk = ",".join(video_ids[i : i + 50])
        v_url = (
            "https://www.googleapis.com/youtube/v3/videos?"
            + urllib.parse.urlencode({"part": "statistics", "id": chunk, "key": api_key})
        )
        res = http_json(v_url)
        for item in res.get("items", []):
            st = item.get("statistics", {})
            stats_by_vid[item["id"]] = {
                "views": int(st.get("viewCount", 0)),
                "likes": int(st.get("likeCount", 0)),
                "comments": int(st.get("commentCount", 0)),
            }
    return subs, stats_by_vid


def fetch_instagram_stats(media_ids: list[str]) -> tuple[int | None, dict[str, dict]]:
    ig_user = os.getenv("IG_USER_ID")
    ig_token = os.getenv("IG_ACCESS_TOKEN")
    if not (ig_user and ig_token):
        return None, {}

    profile = http_json(
        f"{GRAPH_BASE}/{ig_user}?fields=followers_count&access_token={urllib.parse.quote(ig_token)}"
    )
    followers = int(profile.get("followers_count", 0))

    stats_by_mid: dict[str, dict] = {}
    for mid in media_ids:
        try:
            m = http_json(
                f"{GRAPH_BASE}/{mid}?fields=like_count,comments_count&access_token={urllib.parse.quote(ig_token)}"
            )
            views = 0
            try:
                ins = http_json(
                    f"{GRAPH_BASE}/{mid}/insights?metric=plays,reach&access_token={urllib.parse.quote(ig_token)}"
                )
                for row in ins.get("data", []):
                    if row.get("name") in ("plays", "reach") and row.get("values"):
                        views = max(views, int(row["values"][0].get("value", 0)))
            except Exception:
                pass
            stats_by_mid[mid] = {
                "views": views,
                "likes": int(m.get("like_count", 0)),
                "comments": int(m.get("comments_count", 0)),
            }
        except Exception:
            continue
    return followers, stats_by_mid


def window_summary(history: list[dict], days: int) -> dict:
    """Pure math delta over the last `days` snapshots vs previous `days` snapshots."""
    if not history:
        return {
            "days": days,
            "views_delta": 0,
            "views_pct": None,
            "yt_subs_delta": 0,
            "ig_followers_delta": 0,
            "avg_daily_views": 0.0,
            "posts_in_window": 0,
        }
    latest = history[-1]
    idx_start = max(0, len(history) - 1 - days)
    base = history[idx_start]
    views_delta = latest["total_views"] - base["total_views"]
    yt_subs_delta = latest["yt_subs"] - base["yt_subs"]
    ig_fol_delta = latest["ig_followers"] - base["ig_followers"]
    posts_delta = latest["posts_published"] - base["posts_published"]

    # Prior window comparison if enough history exists
    prior_delta = None
    if idx_start > 0:
        idx_prev_start = max(0, idx_start - days)
        prior_delta = base["total_views"] - history[idx_prev_start]["total_views"]

    span = max(1, len(history) - 1 - idx_start)
    return {
        "days": days,
        "views_delta": views_delta,
        "views_pct": pct_change(views_delta, prior_delta) if prior_delta is not None else None,
        "yt_subs_delta": yt_subs_delta,
        "ig_followers_delta": ig_fol_delta,
        "avg_daily_views": round(views_delta / span, 2),
        "posts_in_window": posts_delta,
    }


def main() -> None:
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    prev_data = json.loads(OUT_JSON.read_text(encoding="utf-8")) if OUT_JSON.exists() else {}
    history: list[dict] = prev_data.get("history", [])

    manifest_files = sorted(POSTS_DIR.glob("[0-9][0-9][0-9].json"))
    manifests = [json.loads(p.read_text(encoding="utf-8")) for p in manifest_files]

    yt_ids = [m["youtube"]["video_id"] for m in manifests if m["youtube"].get("video_id")]
    ig_ids = [m["instagram"]["media_id"] for m in manifests if m["instagram"].get("media_id")]

    yt_subs, yt_stats = fetch_youtube_stats(yt_ids)
    ig_followers, ig_stats = fetch_instagram_stats(ig_ids)

    yt_connected = yt_subs is not None
    ig_connected = ig_followers is not None
    mode = "live" if (yt_connected or ig_connected) else "awaiting_keys"

    videos = []
    tot_yt_views = tot_ig_views = tot_likes = tot_comments = 0
    yt_posted = ig_posted = local_ready = 0

    for m in manifests:
        y = m["youtube"]
        ig = m["instagram"]
        if m.get("local_render"):
            local_ready += 1
        if y["status"] == "posted":
            yt_posted += 1
        if ig["status"] == "posted":
            ig_posted += 1

        ys = yt_stats.get(y.get("video_id") or "", {"views": 0, "likes": 0, "comments": 0})
        igs = ig_stats.get(ig.get("media_id") or "", {"views": 0, "likes": 0, "comments": 0})

        views = ys["views"] + igs["views"]
        likes = ys["likes"] + igs["likes"]
        comments = ys["comments"] + igs["comments"]
        eng = round(((likes + comments) / views) * 100.0, 2) if views > 0 else 0.0

        tot_yt_views += ys["views"]
        tot_ig_views += igs["views"]
        tot_likes += likes
        tot_comments += comments

        videos.append({
            "id": m["id"],
            "sheet": m["sheet"],
            "series": m["series"],
            "title": m["title"],
            "yt_status": y["status"],
            "yt_url": y.get("url"),
            "yt_views": ys["views"],
            "yt_likes": ys["likes"],
            "yt_comments": ys["comments"],
            "ig_status": ig["status"],
            "ig_url": ig.get("url"),
            "ig_views": igs["views"],
            "ig_likes": igs["likes"],
            "ig_comments": igs["comments"],
            "total_views": views,
            "total_likes": likes,
            "total_comments": comments,
            "engagement_pct": eng,
            "posted_at": y.get("posted_at") or ig.get("posted_at"),
        })

    # Append/replace today's snapshot only when live APIs return data
    if mode == "live":
        snap = {
            "date": today_utc(),
            "yt_subs": yt_subs or 0,
            "ig_followers": ig_followers or 0,
            "yt_views": tot_yt_views,
            "ig_views": tot_ig_views,
            "total_views": tot_yt_views + tot_ig_views,
            "total_likes": tot_likes,
            "total_comments": tot_comments,
            "posts_published": yt_posted + ig_posted,
        }
        if history and history[-1]["date"] == snap["date"]:
            history[-1] = snap
        else:
            history.append(snap)
        history = history[-365:]

    payload = {
        "updated_at": now_iso(),
        "mode": mode,
        "connections": {
            "youtube": yt_connected,
            "instagram": ig_connected,
        },
        "totals": {
            "manifests_total": len(manifests),
            "local_renders_ready": local_ready,
            "yt_posted": yt_posted,
            "ig_posted": ig_posted,
            "yt_subs": yt_subs if yt_subs is not None else 0,
            "ig_followers": ig_followers if ig_followers is not None else 0,
            "yt_views": tot_yt_views,
            "ig_views": tot_ig_views,
            "total_views": tot_yt_views + tot_ig_views,
            "total_likes": tot_likes,
            "total_comments": tot_comments,
            "avg_engagement_pct": round(((tot_likes + tot_comments) / (tot_yt_views + tot_ig_views)) * 100.0, 2)
            if (tot_yt_views + tot_ig_views) > 0
            else 0.0,
        },
        "windows": {
            "daily": window_summary(history, 1),
            "weekly": window_summary(history, 7),
            "monthly": window_summary(history, 30),
        },
        "history": history,
        "videos": videos,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"OK: wrote {OUT_JSON} (mode={mode}, manifests={len(manifests)}, history_days={len(history)})")


if __name__ == "__main__":
    main()
