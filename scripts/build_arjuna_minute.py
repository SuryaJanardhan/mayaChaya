"""Render, assemble and verify the one-minute Arjuna film."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

from arjuna_shots import SHOTS


HERE = Path(__file__).resolve().parent
FFMPEG = ("ffmpeg", "-hide_banner", "-nostdin", "-loglevel", "error", "-y")


def run(*command, **options):
    return subprocess.run(command, check=True, **options)


def encode(output, frames):
    run(sys.executable, str(HERE / "arjuna_audio.py"), str(output))
    segments = output / "segments"
    segments.mkdir(exist_ok=True)
    for name, start, stop, rate, *_ in SHOTS:
        length = stop - start
        folder = frames / name
        expected = [folder / f"{index:04d}.png" for index in range(length * rate)]
        if missing := [path.name for path in expected if not path.is_file()]:
            raise ValueError(f"{name} missing source frames: {missing[:6]}")
        print(f"Assembling {name}", flush=True)
        run(*FFMPEG, "-framerate", str(rate), "-i", str(folder / "%04d.png"), "-an",
            "-vf", "nlmeans=s=5:p=5:r=9,hqdn3d=2.8:2:3.4:2.8,framerate=fps=24:scene=100,"
                   "tpad=stop_mode=clone:stop_duration=1",
            "-frames:v", str(length * 24), "-c:v", "libx264", "-preset", "fast",
            "-crf", "14", "-pix_fmt", "yuv420p", str(segments / f"{name}.mp4"))
    playlist = "".join(f"file 'segments/{name}.mp4'\n" for name, *_ in SHOTS)
    (output / "playlist.txt").write_text(playlist)
    title = (
        "drawtext=font=DejaVu Serif:text=ARJUNA:fontcolor=0xffe5ae:"
        "fontsize=w*0.091:x=(w-tw)/2:y=h*0.10:shadowcolor=black:shadowx=2:shadowy=2:"
        "alpha='max(0,min(1,min(t/0.55,(5.45-t)/0.70)))'"
    )
    subtitle = (
        "drawtext=font=DejaVu Serif:text=The Eye of the Bird:fontcolor=0xfff4e1:"
        "fontsize=w*0.044:x=(w-tw)/2:y=h*0.169:shadowcolor=black:shadowx=1:shadowy=2:"
        "alpha='max(0,min(1,min(t/0.55,(5.45-t)/0.70)))'"
    )
    captions = (
        "subtitles=captions.srt:force_style='FontName=DejaVu Sans,FontSize=15,"
        "Outline=1.5,Shadow=0.5,MarginV=27,Alignment=2'"
    )
    filters = f"scale=720:1280:flags=lanczos,setsar=1,{title},{subtitle},{captions},fade=t=in:d=0.55,fade=t=out:st=58.8:d=1.2"
    print("Encoding the 60-second master", flush=True)
    run(*FFMPEG, "-f", "concat", "-safe", "0", "-i", "playlist.txt", "-i", "audio.wav",
        "-map", "0:v:0", "-map", "1:a:0", "-vf", filters, "-af", "volume=4dB",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-t", "60",
        ".arjuna-minute.mp4", cwd=output)
    pending = output / ".arjuna-minute.mp4"
    probe = json.loads(run("ffprobe", "-v", "error", "-count_frames", "-show_streams",
                           "-of", "json", str(pending), capture_output=True, text=True).stdout)
    video, audio = probe["streams"]
    exact = (video["codec_name"], video["width"], video["height"], video["avg_frame_rate"],
             video["nb_read_frames"], video["duration"], audio["codec_name"],
             audio["sample_rate"], audio["duration"])
    if exact != ("h264", 720, 1280, "24/1", "1440", "60.000000", "aac", "48000", "60.000000"):
        raise ValueError(f"Unexpected output format: {exact}")
    run(*FFMPEG, "-xerror", "-i", str(pending), "-map", "0:v:0", "-map", "0:a:0", "-f", "null", "-")
    result = output / "arjuna-minute.mp4"
    pending.replace(result)
    (output / "ffprobe.json").write_text(json.dumps(probe, indent=2) + "\n")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blend", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--encode-only", action="store_true")
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    with (output / "render.log").open("a") as log:
        began = time.monotonic()
        frames = output / "frames"
        if not args.encode_only:
            run("blender", "-b", str(args.blend.resolve()), "-t", "2", "--python-exit-code", "1",
                "--python", str(HERE / "arjuna_minute_scene.py"), "--", "--output", str(frames),
                stdout=log, stderr=subprocess.STDOUT)
        result = encode(output, frames)
    report = {"seconds": 60, "frames": 1440, "source_resolution": [432, 768],
              "finish": "shot-local spatial and temporal denoise with frame blending",
              "source_frames": sum((stop - start) * rate for _, start, stop, rate, *_ in SHOTS),
              "wall_seconds": round(time.monotonic() - began, 2),
              "mp4_sha256": hashlib.sha256(result.read_bytes()).hexdigest()}
    (output / "run-report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(result)


if __name__ == "__main__":
    main()
