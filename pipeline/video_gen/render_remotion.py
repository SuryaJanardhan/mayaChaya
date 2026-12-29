#!/usr/bin/env python3
"""Render Remotion ThrillerDocumentary boards + stitch with CC B-roll, voice, BGM, and burned captions."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
STUDIO_DIR = ROOT.parent / "studio"
sys.path.insert(0, str(ROOT))

from reviewers.gatekeeper import run_gatekeeper  # noqa: E402
from shared.schema import EpisodeSpec  # noqa: E402
from video_gen.copyright_check import enforce_copyright_fallback  # noqa: E402
from video_gen.intro_outro import build_intro, build_outro  # noqa: E402
from video_gen.thumbnail_gen import generate_thumbnail  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Render episode with Remotion ThrillerDocumentary + CC B-roll.")
    parser.add_argument("--episode", required=True)
    parser.add_argument("--audio-dir", required=True)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--channel-name", default="SuryaEcos")
    parser.add_argument("--with-intro-outro", action="store_true")
    args = parser.parse_args()

    spec = EpisodeSpec.from_json(Path(args.episode))
    enforce_copyright_fallback(spec.segments)

    audio_dir = Path(args.audio_dir)
    timestamps = json.loads((audio_dir / "timestamps.json").read_text(encoding="utf-8"))
    ts_map = {t["id"]: t for t in timestamps}

    out_dir = Path(args.out_dir)
    clips_dir = out_dir / "clips"
    clips_dir.mkdir(parents=True, exist_ok=True)

    # 1. Render full Remotion ThrillerDocumentary track
    remotion_segments = []
    for seg in spec.segments:
        t = ts_map[seg.id]
        remotion_segments.append(
            {
                "id": seg.id,
                "chapter": seg.chapter,
                "narration": seg.narration,
                "visual_kind": seg.visual_kind,
                "headline": seg.headline,
                "body_points": seg.body_points,
                "highlight_quote": seg.highlight_quote,
                "start_sec": float(t["start_sec"]),
                "end_sec": float(t["end_sec"]),
                "source_label": (seg.provenance.attribution if seg.provenance else "Primary Record"),
            }
        )

    props_path = out_dir / "remotion_props.json"
    props_path.write_text(
        json.dumps({"channelName": args.channel_name, "title": spec.title, "segments": remotion_segments}, indent=2),
        encoding="utf-8",
    )
    remotion_mp4 = out_dir / "remotion_base.mp4"
    subprocess.run(
        [
            "npx",
            "remotion",
            "render",
            "src/index.ts",
            "ThrillerDocumentary",
            str(remotion_mp4.resolve()),
            f"--props={props_path.resolve()}",
        ],
        cwd=str(STUDIO_DIR),
        check=True,
    )

    # 2. Slice Remotion base and interleave CC B-roll clips on source_video beats
    concat_entries: list[str] = []
    for seg in spec.segments:
        t = ts_map[seg.id]
        start_s = float(t["start_sec"])
        dur = max(0.5, float(t["end_sec"]) - start_s)
        clip_mp4 = clips_dir / f"{seg.id}.mp4"

        if seg.visual_kind == "source_video" and seg.asset_path and Path(seg.asset_path).exists():
            # Crop out corner TV logos/tickers, apply smooth zoom-in + documentary grade
            frames = max(15, int(round(dur * 30)))
            vf_broll = (
                f"crop=iw*0.82:ih*0.78:iw*0.09:ih*0.08,"
                f"scale=2040:1148,"
                f"zoompan=z='min(zoom+0.0004,1.06)':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1920x1080:fps=30,"
                f"eq=contrast=1.05:saturation=0.92,"
                f"fade=t=in:st=0:d=0.18,format=yuv420p"
            )
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-stream_loop", "-1", "-ss", "2.5", "-i", seg.asset_path,
                    "-t", f"{dur:.3f}",
                    "-vf", vf_broll,
                    "-an", "-c:v", "libx264", "-preset", "veryfast",
                    str(clip_mp4),
                ],
                check=True,
            )
        else:
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-ss", f"{start_s:.3f}", "-i", str(remotion_mp4),
                    "-t", f"{dur:.3f}",
                    "-c:v", "libx264", "-preset", "veryfast", "-an",
                    str(clip_mp4),
                ],
                check=True,
            )
        concat_entries.append(f"file '{clip_mp4.resolve()}'")

    concat_txt = out_dir / "video_concat.txt"
    concat_txt.write_text("\n".join(concat_entries) + "\n", encoding="utf-8")
    silent_mp4 = out_dir / "silent.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(silent_mp4)], check=True)

    # 3. Mix audio + burn 1-line captions
    body_mp4 = out_dir / "body.mp4"
    srt_file = audio_dir / "captions.srt"
    sub_style = "FontName=DejaVu Sans,FontSize=14,PrimaryColour=&H00FFFFFF,OutlineColour=&H00111827,BorderStyle=3,BackColour=&H99111827,Outline=1,Shadow=0,MarginV=22"
    esc_srt = str(srt_file).replace(":", "\\:")
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(silent_mp4), "-i", str(audio_dir / "audio.wav"),
            "-vf", f"subtitles='{esc_srt}':force_style='{sub_style}'",
            "-c:v", "libx264", "-preset", "veryfast", "-c:a", "aac", "-b:a", "192k", "-shortest",
            str(body_mp4),
        ],
        check=True,
    )

    final_mp4 = out_dir / "final.mp4"
    if args.with_intro_outro:
        intro_mp4 = build_intro(args.channel_name, "Politics • Business • Tech — Real Math", clips_dir / "intro.mp4")
        outro_mp4 = build_outro(args.channel_name, "Question the headline. Follow the numbers.", clips_dir / "outro.mp4")
        wrap_txt = out_dir / "wrap_concat.txt"
        wrap_txt.write_text(f"file '{intro_mp4.resolve()}'\nfile '{body_mp4.resolve()}'\nfile '{outro_mp4.resolve()}'\n", encoding="utf-8")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(wrap_txt), "-c", "copy", str(final_mp4)], check=True)
    else:
        final_mp4.write_bytes(body_mp4.read_bytes())

    generate_thumbnail("₹9.74 LAKH CRORE DEBT", args.channel_name, out_dir / "thumbnail.png")
    (out_dir / "captions.srt").write_text(srt_file.read_text(encoding="utf-8"), encoding="utf-8")
    (out_dir / "metadata.json").write_text(
        json.dumps(
            {
                "episode_id": spec.episode_id,
                "channel_key": spec.channel_key,
                "language": spec.language,
                "title": spec.title,
                "description": spec.description,
                "tags": spec.tags,
                "privacy_status": spec.privacy_status,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    report = run_gatekeeper(Path(args.episode), audio_dir / "audio.wav", final_mp4, out_dir / "review_report.json")
    print(f"[render_remotion] {report.status} -> {final_mp4} (sheet: {report.contact_sheet})")


if __name__ == "__main__":
    main()
