#!/usr/bin/env python3
"""
Unified YouTube Shorts + Instagram Reels publisher for GitHub Actions (3x daily cron).
Reads studio/posts/001.json .. 100.json, picks the next pending manifest (or --post-id),
uploads to both platforms via official APIs using env secrets, and updates the manifest JSON.

Required GitHub Secrets / Env Vars:
  YouTube Shorts (official Data API v3, OAuth2 refresh token):
    YT_CLIENT_ID
    YT_CLIENT_SECRET
    YT_REFRESH_TOKEN
  Instagram Reels (official Meta Graph API v21.0, requires public HTTPS MP4 URL):
    IG_USER_ID
    IG_ACCESS_TOKEN
  Optional (if manifest storage.video_url is empty, builds signed/public URL from Supabase):
    SUPABASE_URL
    SUPABASE_SERVICE_ROLE_KEY   (used only for downloading/signing private bucket objects)
"""
import argparse
import datetime as dt
import json
import os
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
POSTS_DIR = ROOT / "studio/posts"
GRAPH_BASE = "https://graph.facebook.com/v21.0"


def now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def list_manifests() -> list[Path]:
    return sorted(POSTS_DIR.glob("[0-9][0-9][0-9].json"))


def pick_next_manifests(post_id: str | None, count: int) -> list[Path]:
    if post_id:
        p = POSTS_DIR / f"{int(post_id):03d}.json"
        if not p.exists():
            sys.exit(f"Manifest not found: {p}")
        return [p]
    picked: list[Path] = []
    for p in list_manifests():
        m = json.loads(p.read_text(encoding="utf-8"))
        if not m.get("ready_to_post", False):
            continue
        yt_done = m["youtube"]["status"] == "posted"
        ig_done = m["instagram"]["status"] == "posted"
        if not (yt_done and ig_done):
            picked.append(p)
            if len(picked) >= max(1, count):
                break
    return picked


def upload_tracker_to_supabase() -> None:
    supa_url = os.getenv("SUPABASE_URL", "").rstrip("/")
    service_key = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")
    xlsx = POSTS_DIR / "mayaChaya-300-tracker.xlsx"
    if not (supa_url and service_key and xlsx.exists()):
        return
    req = urllib.request.Request(
        f"{supa_url}/storage/v1/object/mayachaya-all-300/tracker/mayaChaya-300-tracker.xlsx",
        data=xlsx.read_bytes(),
        method="POST",
        headers={
            "apikey": service_key,
            "Authorization": f"Bearer {service_key}",
            "Content-Type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            "x-upsert": "true",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            print(f"TRACKER_SUPA_OK HTTP {r.status}")
    except Exception as exc:
        print(f"WARN: tracker Supabase upload failed: {exc}", file=sys.stderr)


def send_result_email(results: list[dict], remaining: int, slot_label: str) -> None:
    host = os.getenv("SMTP_HOST", "")
    port = int(os.getenv("SMTP_PORT", "587") or 587)
    user = os.getenv("SMTP_USER", "")
    pw = os.getenv("SMTP_PASS", "")
    sender = os.getenv("SMTP_FROM", user)
    to_addr = os.getenv("SMTP_TO", "")
    if not (host and user and pw and sender and to_addr and results):
        print("EMAIL_SKIP: missing SMTP secrets or no results")
        return

    import smtplib
    from email.mime.multipart import MIMEMultipart
    from email.mime.text import MIMEText

    subject = f"mayaChaya {slot_label}: {len(results)} Short(s) processed ({remaining} left in queue)"
    txt_lines = [f"mayaChaya Auto-Publish Report ({slot_label})", f"Remaining queue: {remaining}/300", ""]
    html_rows = []
    for r in results:
        txt_lines.append(f"#{r['id']} — {r['title']}")
        txt_lines.append(f"  YouTube:   {r['yt_status']} {r['yt_url'] or r['yt_err'] or ''}".rstrip())
        txt_lines.append(f"  Instagram: {r['ig_status']} {r['ig_url'] or r['ig_err'] or ''}".rstrip())
        txt_lines.append("")
        yt_cell = f'<a href="{r["yt_url"]}">{r["yt_url"]}</a>' if r["yt_url"] else (r["yt_err"] or r["yt_status"])
        ig_cell = f'<a href="{r["ig_url"]}">{r["ig_url"]}</a>' if r["ig_url"] else (r["ig_err"] or r["ig_status"])
        html_rows.append(
            f"<tr><td style='padding:6px 10px;border:1px solid #ddd;'>#{r['id']}</td>"
            f"<td style='padding:6px 10px;border:1px solid #ddd;'>{r['title']}</td>"
            f"<td style='padding:6px 10px;border:1px solid #ddd;'>{r['yt_status']}: {yt_cell}</td>"
            f"<td style='padding:6px 10px;border:1px solid #ddd;'>{r['ig_status']}: {ig_cell}</td></tr>"
        )
    html = (
        f"<h3>mayaChaya Auto-Publish Report ({slot_label})</h3>"
        f"<p><b>Remaining queue:</b> {remaining} / 300</p>"
        "<table style='border-collapse:collapse;font-family:Arial,sans-serif;font-size:13px;'>"
        "<tr style='background:#1f2a44;color:#fff;'>"
        "<th style='padding:6px 10px;border:1px solid #ddd;'>ID</th>"
        "<th style='padding:6px 10px;border:1px solid #ddd;'>Title</th>"
        "<th style='padding:6px 10px;border:1px solid #ddd;'>YouTube</th>"
        "<th style='padding:6px 10px;border:1px solid #ddd;'>Instagram</th></tr>"
        + "".join(html_rows)
        + "</table>"
        "<p style='font-size:12px;color:#555;'>Tracker updated in Git: <code>studio/posts/mayaChaya-300-tracker.xlsx</code> &amp; Supabase <code>mayachaya-all-300/tracker/</code>.</p>"
    )

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = to_addr
    msg.attach(MIMEText("\n".join(txt_lines), "plain", "utf-8"))
    msg.attach(MIMEText(html, "html", "utf-8"))

    with smtplib.SMTP(host, port, timeout=30) as srv:
        srv.ehlo()
        if port in (587, 25):
            srv.starttls()
            srv.ehlo()
        srv.login(user, pw)
        srv.sendmail(sender, [a.strip() for a in to_addr.split(",") if a.strip()], msg.as_string())
    print(f"EMAIL_SENT -> {to_addr}")


def resolve_video_url(manifest: dict) -> str | None:
    st = manifest.get("storage", {})
    if st.get("video_url"):
        return st["video_url"]
    supa_url = os.getenv("SUPABASE_URL", "").rstrip("/")
    bucket = st.get("bucket")
    obj = st.get("object_path")
    if not (supa_url and bucket and obj):
        return None
    service_key = os.getenv("SUPABASE_SERVICE_ROLE_KEY")
    if service_key:
        sign_url = f"{supa_url}/storage/v1/object/sign/{bucket}/{urllib.parse.quote(obj, safe='/')}"
        payload = json.dumps({"expiresIn": 3600}).encode("utf-8")
        req = urllib.request.Request(
            sign_url,
            data=payload,
            method="POST",
            headers={
                "apikey": service_key,
                "Authorization": f"Bearer {service_key}",
                "Content-Type": "application/json",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            signed = data.get("signedURL") or data.get("signedUrl")
            if signed:
                return signed if signed.startswith("http") else f"{supa_url}/storage/v1{signed}"
        except urllib.error.HTTPError as e:
            print(f"WARN: sign URL failed HTTP {e.code} for {bucket}/{obj}; falling back to public URL", file=sys.stderr)
    return f"{supa_url}/storage/v1/object/public/{bucket}/{obj}"


def download_file(url: str, dest: Path) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": "mayaChaya-publisher/1.0"})
    with urllib.request.urlopen(req, timeout=180) as resp, dest.open("wb") as f:
        while True:
            chunk = resp.read(1024 * 1024)
            if not chunk:
                break
            f.write(chunk)


def http_json(url: str, method: str = "GET", data: dict | None = None, headers: dict | None = None) -> dict:
    body = urllib.parse.urlencode(data).encode("utf-8") if data is not None else None
    req = urllib.request.Request(url, data=body, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        err_txt = e.read().decode("utf-8", errors="replace")[:500]
        raise RuntimeError(f"HTTP {e.code} {url}: {err_txt}") from e


def upload_youtube(manifest: dict, video_url: str) -> tuple[str, str]:
    client_id = os.getenv("YT_CLIENT_ID")
    client_secret = os.getenv("YT_CLIENT_SECRET")
    refresh_token = os.getenv("YT_REFRESH_TOKEN")
    if not (client_id and client_secret and refresh_token):
        raise RuntimeError("Missing YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN")

    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload

    creds = Credentials(
        token=None,
        refresh_token=refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=client_id,
        client_secret=client_secret,
        scopes=["https://www.googleapis.com/auth/youtube.upload"],
    )
    yt = build("youtube", "v3", credentials=creds, cache_discovery=False)
    y = manifest["youtube"]

    with tempfile.TemporaryDirectory(prefix="mc_yt_") as td:
        mp4 = Path(td) / f"{manifest['id']}.mp4"
        download_file(video_url, mp4)
        snippet = {
            "title": y["title"][:100],
            "description": y["description"],
            "categoryId": y.get("category_id", "24"),
            "defaultLanguage": y.get("default_language", "en"),
            "defaultAudioLanguage": y.get("default_audio_language", "en"),
        }
        if y.get("tags"):
            snippet["tags"] = y["tags"]
        body = {
            "snippet": snippet,
            "status": {
                "privacyStatus": y.get("privacy", "public"),
                "license": y.get("license", "youtube"),
                "embeddable": bool(y.get("embeddable", True)),
                "publicStatsViewable": bool(y.get("public_stats_viewable", True)),
                "selfDeclaredMadeForKids": False,
                "containsSyntheticMedia": bool(y.get("contains_synthetic_media", False)),
            },
        }
        media = MediaFileUpload(str(mp4), mimetype="video/mp4", resumable=True)
        resp = yt.videos().insert(
            part="snippet,status",
            body=body,
            media_body=media,
            notifySubscribers=bool(y.get("notify_subscribers", True)),
        ).execute()
        vid = resp["id"]
        return vid, f"https://youtube.com/shorts/{vid}"


def upload_instagram(manifest: dict, video_url: str) -> tuple[str, str]:
    ig_user = os.getenv("IG_USER_ID")
    ig_token = os.getenv("IG_ACCESS_TOKEN")
    if not (ig_user and ig_token):
        raise RuntimeError("Missing IG_USER_ID / IG_ACCESS_TOKEN")

    ig = manifest["instagram"]
    # 1. Create Reels media container
    create_resp = http_json(
        f"{GRAPH_BASE}/{ig_user}/media",
        method="POST",
        data={
            "media_type": "REELS",
            "video_url": video_url,
            "caption": ig["caption"],
            "share_to_feed": "true" if ig.get("share_to_feed", True) else "false",
            "access_token": ig_token,
        },
    )
    creation_id = create_resp["id"]

    # 2. Poll container processing status (up to ~3 min)
    for _ in range(36):
        st = http_json(
            f"{GRAPH_BASE}/{creation_id}?fields=status_code,status&access_token={urllib.parse.quote(ig_token)}"
        )
        code = st.get("status_code")
        if code == "FINISHED":
            break
        if code in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"IG container failed ({code}): {st}")
        time.sleep(5)
    else:
        raise RuntimeError(f"IG container timed out: {creation_id}")

    # 3. Publish Reel
    pub_resp = http_json(
        f"{GRAPH_BASE}/{ig_user}/media_publish",
        method="POST",
        data={"creation_id": creation_id, "access_token": ig_token},
    )
    media_id = pub_resp["id"]

    # 4. Fetch permalink
    perm = http_json(
        f"{GRAPH_BASE}/{media_id}?fields=permalink&access_token={urllib.parse.quote(ig_token)}"
    )
    return media_id, perm.get("permalink", f"https://www.instagram.com/reel/{media_id}/")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--post-id", default=None, help="Optional specific manifest ID, e.g. 051")
    ap.add_argument("--count", type=int, default=2, help="Number of pending manifests to process per run")
    ap.add_argument("--dry-run", action="store_true", help="Report next manifests and credentials state without uploading")
    ap.add_argument("--platform", choices=["both", "youtube", "instagram"], default="both")
    ap.add_argument("--send-email", action="store_true", help="Email live links summary using SMTP_* secrets")
    args = ap.parse_args()

    yt_configured = all(os.getenv(k) for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"))
    ig_configured = all(os.getenv(k) for k in ("IG_USER_ID", "IG_ACCESS_TOKEN"))

    targets = pick_next_manifests(args.post_id, args.count)
    if not targets:
        print(f"NO_READY_MANIFEST (yt_keys={yt_configured}, ig_keys={ig_configured}). All 300 may be posted.")
        return

    results: list[dict] = []
    any_changed = False
    for mpath in targets:
        manifest = json.loads(mpath.read_text(encoding="utf-8"))
        video_url = resolve_video_url(manifest)
        print(f"TARGET={manifest['id']} title={manifest['title']!r} video_url={bool(video_url)} dry_run={args.dry_run}")

        if args.dry_run or (not yt_configured and not ig_configured):
            print(f"DRY_RUN_OK: yt_keys={yt_configured}, ig_keys={ig_configured}, manifest={mpath.relative_to(ROOT)}")
            continue

        if not video_url:
            print(f"SKIP: no video_url configured for {manifest['id']} (set storage.video_url or SUPABASE_URL)")
            continue

        changed = False
        yt_err = ig_err = ""
        if args.platform in ("both", "youtube") and manifest["youtube"]["status"] != "posted":
            if yt_configured:
                try:
                    vid, url = upload_youtube(manifest, video_url)
                    manifest["youtube"].update({"status": "posted", "video_id": vid, "url": url, "posted_at": now_iso(), "last_error": None})
                    print(f"YT_POSTED: {manifest['id']} -> {url}")
                    changed = True
                except Exception as e:
                    yt_err = str(e)[:400]
                    manifest["youtube"]["last_error"] = yt_err
                    print(f"YT_ERROR: {e}", file=sys.stderr)
                    changed = True
            else:
                print("YT_SKIP: missing GitHub secrets")

        if args.platform in ("both", "instagram") and manifest["instagram"]["status"] != "posted":
            if ig_configured:
                try:
                    mid, url = upload_instagram(manifest, video_url)
                    manifest["instagram"].update({"status": "posted", "media_id": mid, "url": url, "posted_at": now_iso(), "last_error": None})
                    print(f"IG_POSTED: {manifest['id']} -> {url}")
                    changed = True
                except Exception as e:
                    ig_err = str(e)[:400]
                    manifest["instagram"]["last_error"] = ig_err
                    print(f"IG_ERROR: {e}", file=sys.stderr)
                    changed = True
            else:
                print("IG_SKIP: missing GitHub secrets")

        if changed:
            mpath.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            any_changed = True

        results.append({
            "id": manifest["id"],
            "title": manifest["title"],
            "yt_status": manifest["youtube"]["status"],
            "yt_url": manifest["youtube"].get("url") or "",
            "yt_err": yt_err,
            "ig_status": manifest["instagram"]["status"],
            "ig_url": manifest["instagram"].get("url") or "",
            "ig_err": ig_err,
        })

    if any_changed:
        import subprocess
        subprocess.run([sys.executable, str(ROOT / "studio/scripts/build_tracker_xlsx.py")], check=True)
        upload_tracker_to_supabase()

    if args.send_email and results:
        remaining = sum(
            1 for p in list_manifests()
            if not (
                (d := json.loads(p.read_text(encoding="utf-8")))["youtube"]["status"] == "posted"
                and d["instagram"]["status"] == "posted"
            )
        )
        ist_hour = (dt.datetime.now(dt.timezone.utc).hour + 5) % 24
        slot_label = "Morning" if ist_hour < 14 else "Evening"
        send_result_email(results, remaining, slot_label)


if __name__ == "__main__":
    main()
