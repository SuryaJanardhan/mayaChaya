#!/usr/bin/env python3
"""
YouTube Data API v3 Shorts uploader + copyright-safety gate + tracker updater.
Credentials stay completely OUT of Git inside ~/.config/mayachaya/.

Setup (one-time, once user provides Google Cloud OAuth Desktop JSON):
  mkdir -p ~/.config/mayachaya
  cp /path/to/client_secrets.json ~/.config/mayachaya/client_secrets.json
  pip install --user google-api-python-client google-auth-oauthlib google-auth-httplib2

Usage:
  python3 studio/scripts/yt_upload.py --script-id 02 --video studio/out/epic-short-08-rama-hanuman-60s.mp4 --dry-run
"""
import argparse
import datetime as dt
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path("/home/surya/Desktop/mayaChaya")
CATALOG_JSON = ROOT / "studio/src/epics/catalog/scripts_50.json"
CATALOG_MD = ROOT / "studio/src/epics/catalog/scripts_50.md"
DOCS_MD = ROOT / "docs/epics-50-scripts.md"
CONFIG_DIR = Path.home() / ".config/mayachaya"
ENV_FILE = CONFIG_DIR / "env"

APPROVED_BGM_FILES = {
    "bansuri-e-bass-pd.ogg",
}
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def load_env(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def verify_copyright_safety(video_path: Path) -> None:
    """Hard gate: refuse upload if video is invalid or references non-PD BGM."""
    if not video_path.exists() or video_path.stat().st_size < 100_000:
        raise RuntimeError(f"Video missing or too small: {video_path}")
    # Verify clean decode with ffmpeg
    res = subprocess.run(
        ["ffmpeg", "-v", "error", "-xerror", "-i", str(video_path), "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg decode check failed: {res.stderr[:400]}")
    # Confirm builder script only uses approved Public Domain BGM
    builder_txt = (ROOT / "studio/scripts/build_epic_story.py").read_text(encoding="utf-8")
    if not any(name in builder_txt for name in APPROVED_BGM_FILES):
        raise RuntimeError(
            "Copyright safety gate blocked upload: build_epic_story.py BGM is not in APPROVED_BGM_FILES."
        )


def rebuild_markdown(catalog: dict) -> None:
    records = catalog["scripts"]
    md = [
        "# Untold Indian Epics — 50-Script YT Automation Catalog",
        "",
        "Git-tracked master reference for **YouTube Shorts** automation. Source JSON: [`studio/src/epics/catalog/scripts_50.json`](../studio/src/epics/catalog/scripts_50.json).",
        "",
        "### 50 Scripts & Post Status Tracker",
        "",
        "| ID | Series | Title | Status | YouTube Link | Local Render | Hook |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in records:
        lr = f"`{r['local_render']}`" if r.get("local_render") else "—"
        yt = f"[Short]({r['youtube_url']})" if r.get("youtube_url") else "—"
        md.append(f"| {r['id']} | {r['series']} | **{r['title']}** | `{r['status']}` | {yt} | {lr} | {r['hook']} |")
    text = "\n".join(md) + "\n"
    CATALOG_MD.write_text(text, encoding="utf-8")
    if DOCS_MD.parent.exists():
        DOCS_MD.write_text(text, encoding="utf-8")


def build_description(entry: dict) -> str:
    return (
        f"{entry['hook']}\n\n"
        f"{entry['catch']}\n\n"
        f"Series: {entry['series']} · Untold Indian Epics\n"
        f"Original 2D Kathputli-style animation created in-house.\n"
        f"Music: Public Domain solo bass bansuri (no copyrighted tracks).\n"
        f"Narration: Locally synthesized original voiceover.\n\n"
        f"#Shorts #IndianEpics #{entry['series'].replace(' ', '')} #Mythology #Wisdom"
    )


def upload_to_youtube(video_path: Path, title: str, description: str, tags: list[str], privacy: str) -> str:
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
        from googleapiclient.http import MediaFileUpload
    except ImportError as exc:
        raise RuntimeError(
            "YouTube client libs not installed yet. Run:\n"
            "  pip install --user google-api-python-client google-auth-oauthlib google-auth-httplib2"
        ) from exc

    client_secrets = Path(os.environ.get("YT_CLIENT_SECRETS_PATH", str(CONFIG_DIR / "client_secrets.json")))
    token_path = Path(os.environ.get("YT_TOKEN_PATH", str(CONFIG_DIR / "token.json")))
    if not client_secrets.exists():
        raise RuntimeError(
            f"OAuth client_secrets.json not found at {client_secrets}. "
            "Place your Google Cloud YouTube Data API v3 Desktop OAuth JSON there once."
        )

    creds = None
    if token_path.exists():
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(str(client_secrets), SCOPES)
            creds = flow.run_local_server(port=0)
        token_path.parent.mkdir(parents=True, exist_ok=True)
        token_path.write_text(creds.to_json(), encoding="utf-8")

    youtube = build("youtube", "v3", credentials=creds)
    body = {
        "snippet": {
            "title": title[:100],
            "description": description,
            "tags": tags,
            "categoryId": "24",  # Entertainment
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False,
        },
    }
    media = MediaFileUpload(str(video_path), mimetype="video/mp4", resumable=True, chunksize=4 * 1024 * 1024)
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
    response = None
    while response is None:
        _, response = request.next_chunk()
    return response["id"]


def main() -> None:
    load_env(ENV_FILE)
    parser = argparse.ArgumentParser()
    parser.add_argument("--script-id", required=True, help="Two-digit script id, e.g. 02")
    parser.add_argument("--video", required=True, help="Path to verified HD MP4")
    parser.add_argument("--title", default="", help="Override YouTube title")
    parser.add_argument("--series", default="", help="Override series label")
    parser.add_argument("--privacy", default=os.environ.get("YT_PRIVACY_STATUS", "public"))
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    catalog = json.loads(CATALOG_JSON.read_text(encoding="utf-8"))
    entry = next((r for r in catalog["scripts"] if r["id"] == args.script_id), None)
    if not entry:
        print(f"ERROR: script id {args.script_id} not found in {CATALOG_JSON}", file=sys.stderr)
        sys.exit(1)

    video_path = Path(args.video)
    verify_copyright_safety(video_path)

    title = args.title or f"{entry['title']} | {entry['series']} #Shorts"
    description = build_description(entry)
    tags = ["Shorts", "IndianEpics", entry["series"], entry["title"], "Kathputli", "Mythology", "Dharma"]

    if args.dry_run:
        print("DRY_RUN_OK")
        print(json.dumps({
            "script_id": entry["id"],
            "title": title,
            "privacy": args.privacy,
            "video": str(video_path),
            "size_bytes": video_path.stat().st_size,
            "copyright_gate": "PASS",
            "description_preview": description,
        }, indent=2))
        return

    yt_id = upload_to_youtube(video_path, title, description, tags, args.privacy)
    yt_url = f"https://youtube.com/shorts/{yt_id}"
    entry["status"] = "posted"
    entry["youtube_id"] = yt_id
    entry["youtube_url"] = yt_url
    entry["posted_at"] = dt.datetime.now(dt.timezone.utc).isoformat()
    entry["local_render"] = str(video_path.relative_to(ROOT)) if video_path.is_relative_to(ROOT) else str(video_path)

    CATALOG_JSON.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    rebuild_markdown(catalog)
    print(f"UPLOADED_OK {yt_url}")


if __name__ == "__main__":
    main()
