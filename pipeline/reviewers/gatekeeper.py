#!/usr/bin/env python3
"""Module 3.5: reviewers/gatekeeper — Audits script, copyright, audio, and final video before R2/YT push."""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, field
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from shared.schema import EpisodeSpec  # noqa: E402
from video_gen.copyright_check import verify_segment_provenance  # noqa: E402


@dataclass
class ReviewReport:
    status: str  # "PASS" | "REJECT"
    checks: dict[str, dict] = field(default_factory=dict)
    contact_sheet: str = ""


def review_script(spec: EpisodeSpec) -> dict:
    issues: list[str] = []
    if len(spec.segments) < 2:
        issues.append("too_few_segments (<2)")
    if not spec.title.strip() or not spec.description.strip():
        issues.append("missing_title_or_description")

    for seg in spec.segments:
        words = len(seg.narration.split())
        if words < 4:
            issues.append(f"{seg.id}: narration too short ({words} words)")
        if words > 35:
            issues.append(f"{seg.id}: narration too dense for 5s beat ({words} words)")

    return {"pass": len(issues) == 0, "issues": issues, "segment_count": len(spec.segments)}


def review_copyright(spec: EpisodeSpec) -> dict:
    issues: list[str] = []
    for seg in spec.segments:
        ok, reason = verify_segment_provenance(seg)
        if not ok:
            issues.append(f"{seg.id}: {reason}")
    return {"pass": len(issues) == 0, "issues": issues}


def review_audio(audio_wav: Path, allow_silent_mock: bool = False) -> dict:
    if not audio_wav.exists():
        return {"pass": False, "issues": ["missing_audio_wav"]}

    proc = subprocess.run(
        ["ffmpeg", "-i", str(audio_wav), "-af", "volumedetect", "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    stderr = proc.stderr
    max_m = re.search(r"max_volume:\s*([-\d.]+)\s*dB", stderr)
    mean_m = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", stderr)
    max_db = float(max_m.group(1)) if max_m else -91.0
    mean_db = float(mean_m.group(1)) if mean_m else -91.0

    issues: list[str] = []
    if max_db > -0.3:
        issues.append(f"audio_clipping (max_volume={max_db} dB)")
    if not allow_silent_mock and mean_db < -55.0:
        issues.append(f"audio_too_quiet_or_silent (mean_volume={mean_db} dB)")

    return {"pass": len(issues) == 0, "issues": issues, "max_db": max_db, "mean_db": mean_db}


def review_video_and_make_contact_sheet(video_mp4: Path, out_sheet: Path) -> dict:
    if not video_mp4.exists():
        return {"pass": False, "issues": ["missing_final_mp4"]}

    probe = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "stream=codec_type,width,height:format=duration",
            "-of",
            "json",
            str(video_mp4),
        ],
        text=True,
    )
    info = json.loads(probe)
    streams = info.get("streams", [])
    v_streams = [s for s in streams if s.get("codec_type") == "video"]
    a_streams = [s for s in streams if s.get("codec_type") == "audio"]
    dur = float(info.get("format", {}).get("duration", 0.0))

    issues: list[str] = []
    if not v_streams:
        issues.append("no_video_stream")
    else:
        w, h = v_streams[0].get("width"), v_streams[0].get("height")
        if (w, h) != (1920, 1080):
            issues.append(f"unexpected_resolution ({w}x{h}, expected 1920x1080)")
    if not a_streams:
        issues.append("no_audio_stream")
    if dur < 1.0:
        issues.append(f"video_too_short ({dur:.2f}s)")

    out_sheet.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            str(video_mp4),
            "-vf",
            "fps=1/4,scale=480:270,tile=3x2",
            "-frames:v",
            "1",
            str(out_sheet),
        ],
        check=True,
    )
    return {"pass": len(issues) == 0, "issues": issues, "duration_sec": round(dur, 2)}


def run_gatekeeper(
    episode_json: Path,
    audio_wav: Path,
    video_mp4: Path,
    out_report: Path,
    allow_silent_mock: bool = False,
) -> ReviewReport:
    spec = EpisodeSpec.from_json(episode_json)
    sheet_path = out_report.parent / "contact_sheet.png"

    checks = {
        "script": review_script(spec),
        "copyright": review_copyright(spec),
        "audio": review_audio(audio_wav, allow_silent_mock=allow_silent_mock),
        "video": review_video_and_make_contact_sheet(video_mp4, sheet_path),
    }
    all_pass = all(c["pass"] for c in checks.values())
    report = ReviewReport(
        status="PASS" if all_pass else "REJECT",
        checks=checks,
        contact_sheet=str(sheet_path) if sheet_path.exists() else "",
    )
    out_report.parent.mkdir(parents=True, exist_ok=True)
    out_report.write_text(json.dumps(asdict(report), indent=2), encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Gatekeeper reviewer for script, copyright, audio, and video.")
    parser.add_argument("--episode", required=True)
    parser.add_argument("--audio", required=True)
    parser.add_argument("--video", required=True)
    parser.add_argument("--out", required=True, help="Output review_report.json")
    parser.add_argument("--allow-silent-mock", action="store_true")
    args = parser.parse_args()

    report = run_gatekeeper(
        Path(args.episode),
        Path(args.audio),
        Path(args.video),
        Path(args.out),
        allow_silent_mock=args.allow_silent_mock,
    )
    print(f"[gatekeeper] {report.status} -> {args.out}")
    if report.status != "PASS":
        print(json.dumps(report.checks, indent=2))
        sys.exit(1)


if __name__ == "__main__":
    main()
