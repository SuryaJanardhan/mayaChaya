#!/usr/bin/env python3
"""Module 4: yt_pusher — Pulls 1 queued video from Cloudflare R2, pushes to YouTube + captions, emails summary.

Can run on GitHub Actions (cron) OR locally (--local-dir / --episode-id).
"""

from __future__ import annotations

import argparse
from email.message import EmailMessage
import json
import os
from pathlib import Path
import smtplib
import tempfile


def get_r2_client():
    import boto3  # type: ignore

    return boto3.client(
        "s3",
        endpoint_url=os.environ["R2_ENDPOINT_URL"],
        aws_access_key_id=os.environ["R2_ACCESS_KEY_ID"],
        aws_secret_access_key=os.environ["R2_SECRET_ACCESS_KEY"],
        region_name="auto",
    )


def pick_next_episode_from_r2(client, bucket: str, episode_id: str = "") -> str | None:
    if episode_id:
        return episode_id
    resp = client.list_objects_v2(Bucket=bucket, Prefix="queue/", Delimiter="/")
    prefixes = sorted(p["Prefix"] for p in resp.get("CommonPrefixes", []))
    if not prefixes:
        return None
    return prefixes[0].strip("/").split("/", 1)[1]


def download_episode_from_r2(client, bucket: str, episode_id: str, dest: Path) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    for fname in ["final.mp4", "captions.srt", "metadata.json"]:
        key = f"queue/{episode_id}/{fname}"
        client.download_file(bucket, key, str(dest / fname))
    try:
        client.download_file(bucket, f"queue/{episode_id}/thumbnail.png", str(dest / "thumbnail.png"))
    except Exception:
        pass


def mark_published_in_r2(client, bucket: str, episode_id: str) -> None:
    for fname in ["final.mp4", "thumbnail.png", "captions.srt", "metadata.json"]:
        src_key = f"queue/{episode_id}/{fname}"
        dst_key = f"published/{episode_id}/{fname}"
        try:
            client.copy_object(Bucket=bucket, CopySource={"Bucket": bucket, "Key": src_key}, Key=dst_key)
            client.delete_object(Bucket=bucket, Key=src_key)
        except Exception:
            pass


def build_youtube_service():
    from google.auth.transport.requests import Request  # type: ignore
    from google.oauth2.credentials import Credentials  # type: ignore
    from googleapiclient.discovery import build  # type: ignore

    creds = Credentials(
        token=None,
        refresh_token=os.environ["YT_REFRESH_TOKEN"],
        token_uri="https://oauth2.googleapis.com/token",
        client_id=os.environ["YT_CLIENT_ID"],
        client_secret=os.environ["YT_CLIENT_SECRET"],
        scopes=["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.force-ssl"],
    )
    creds.refresh(Request())
    return build("youtube", "v3", credentials=creds)


def upload_video_and_captions(yt, work_dir: Path) -> str:
    from googleapiclient.http import MediaFileUpload  # type: ignore

    meta = json.loads((work_dir / "metadata.json").read_text(encoding="utf-8"))
    body = {
        "snippet": {
            "title": meta["title"][:100],
            "description": meta["description"][:5000],
            "tags": meta.get("tags", [])[:30],
            "categoryId": "27",  # Education
            "defaultLanguage": meta.get("language", "en"),
        },
        "status": {
            "privacyStatus": meta.get("privacy_status", "public"),
            "selfDeclaredMadeForKids": False,
        },
        "paidProductPlacementDetails": {"hasPaidProductPlacement": False},
    }

    media = MediaFileUpload(str(work_dir / "final.mp4"), chunksize=8 * 1024 * 1024, resumable=True)
    req = yt.videos().insert(part="snippet,status,paidProductPlacementDetails", body=body, media_body=media)
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    video_id = resp["id"]

    srt_path = work_dir / "captions.srt"
    if srt_path.exists():
        cap_media = MediaFileUpload(str(srt_path), mimetype="application/x-subrip")
        yt.captions().insert(
            part="snippet",
            body={
                "snippet": {
                    "videoId": video_id,
                    "language": meta.get("language", "en"),
                    "name": f"Auto-{meta.get('language', 'en')}",
                    "isDraft": False,
                }
            },
            media_body=cap_media,
        ).execute()

    thumb_path = work_dir / "thumbnail.png"
    if thumb_path.exists():
        yt.thumbnails().set(
            videoId=video_id,
            media_body=MediaFileUpload(str(thumb_path), mimetype="image/png"),
        ).execute()

    return video_id


def send_email(subject: str, body_text: str) -> None:
    host = os.getenv("SMTP_HOST")
    if not host:
        print(f"[yt_pusher] Email skipped (SMTP_HOST unset): {subject}")
        return

    msg = EmailMessage()
    msg["From"] = os.environ["SMTP_FROM"]
    msg["To"] = os.environ["SMTP_TO"]
    msg["Subject"] = subject
    msg.set_content(body_text)

    port = int(os.getenv("SMTP_PORT", "587"))
    with smtplib.SMTP(host, port) as server:
        server.starttls()
        server.login(os.environ["SMTP_USER"], os.environ["SMTP_PASS"])
        server.send_message(msg)
    print(f"[yt_pusher] Email sent -> {os.environ['SMTP_TO']}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Push 1 queued video from R2 (or local dir) to YouTube.")
    parser.add_argument("--episode-id", default="", help="Optional specific episode_id in R2 queue/")
    parser.add_argument("--local-dir", default="", help="Optional local folder containing final.mp4 + metadata.json")
    parser.add_argument("--dry-run", action="store_true", help="Validate config/files without uploading to YouTube")
    args = parser.parse_args()

    if args.local_dir:
        work_dir = Path(args.local_dir)
        meta = json.loads((work_dir / "metadata.json").read_text(encoding="utf-8"))
        if args.dry_run:
            print(f"[yt_pusher] DRY-RUN OK (local): {meta['title']} ({work_dir / 'final.mp4'})")
            return
        yt = build_youtube_service()
        vid = upload_video_and_captions(yt, work_dir)
        url = f"https://www.youtube.com/watch?v={vid}"
        send_email(f"Uploaded: {meta['title']}", f"YouTube URL: {url}\nEpisode: {meta['episode_id']}")
        print(f"[yt_pusher] Uploaded -> {url}")
        return

    client = get_r2_client()
    bucket = os.environ["R2_BUCKET"]
    ep_id = pick_next_episode_from_r2(client, bucket, args.episode_id)
    if not ep_id:
        print("[yt_pusher] Queue is empty. Nothing to push.")
        return

    with tempfile.TemporaryDirectory() as tmp:
        work_dir = Path(tmp) / ep_id
        download_episode_from_r2(client, bucket, ep_id, work_dir)
        meta = json.loads((work_dir / "metadata.json").read_text(encoding="utf-8"))
        if args.dry_run:
            print(f"[yt_pusher] DRY-RUN OK (R2): {ep_id} -> {meta['title']}")
            return
        yt = build_youtube_service()
        vid = upload_video_and_captions(yt, work_dir)
        mark_published_in_r2(client, bucket, ep_id)
        url = f"https://www.youtube.com/watch?v={vid}"
        send_email(f"Uploaded: {meta['title']}", f"YouTube URL: {url}\nEpisode: {ep_id}")
        print(f"[yt_pusher] Uploaded & archived -> {url}")


if __name__ == "__main__":
    main()
