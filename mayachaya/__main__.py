"""Validate, render, resume and verify the video proof."""

import argparse
from array import array
import fcntl
import hashlib
import json
import math
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import time
import wave
import zlib


SCENE = Path(__file__).with_name("scene.py")
RIGGED_SCENE = SCENE.with_name("rigged_scene.py")
ASSET_LOCK = SCENE.parent.parent / "assets" / "arjuna-base.lock.json"
FIELDS = {"version", "shot", "frames", "fps", "cue_frame", "width", "height", "samples", "seed"}


def run(*args, capture=False, log=None):
    result = subprocess.run(
        args, check=True, text=True, capture_output=capture, stdout=log,
        stderr=subprocess.STDOUT if log else None,
    )
    return result.stdout


def validate(path):
    config = json.loads(path.read_text())
    if not isinstance(config, dict) or set(config) - {"asset"} != FIELDS:
        raise ValueError("Expected exactly the version 1 video proof fields")
    if "asset" in config and config["asset"] != "arjuna-base":
        raise ValueError("Unsupported character asset")
    if any(type(config[key]) is not int for key in FIELDS - {"shot"}):
        raise ValueError("Numeric settings must be integers")
    if (config["version"], config["shot"], config["frames"], config["fps"]) != (
        1, "ruin-traveler", 120, 24
    ):
        raise ValueError("This compiler supports the five-second ruin-traveler shot")
    if not 2 <= config["cue_frame"] <= config["frames"] - 12:
        raise ValueError("Cue must leave room for its fade")
    if (config["width"], config["height"]) not in {(360, 640), (720, 1280)}:
        raise ValueError("Expected a supported 9:16 resolution")
    if not 1 <= config["samples"] <= 128 or not 0 <= config["seed"] < 2**31:
        raise ValueError("Invalid Cycles samples or seed")
    return config


def write_json(path, value):
    pending = path.with_suffix(".tmp")
    pending.write_text(json.dumps(value, indent=2) + "\n")
    pending.replace(path)


def valid_png(path, width, height):
    if not path.is_file():
        return False
    with path.open("rb") as stream:
        header = stream.read(24)
        if len(header) != 24 or header[:16] != b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR":
            return False
        if struct.unpack(">II", header[16:]) != (width, height):
            return False
        stream.seek(8)
        while prefix := stream.read(8):
            if len(prefix) != 8:
                return False
            length, kind = struct.unpack(">I4s", prefix)
            if length > 16 * 1024 * 1024:
                return False
            data = stream.read(length)
            checksum = stream.read(4)
            if len(data) != length or len(checksum) != 4:
                return False
            if zlib.crc32(data, zlib.crc32(kind)) != int.from_bytes(checksum, "big"):
                return False
            if kind == b"IEND":
                return length == 0 and not stream.read(1)
        return False


def soundtrack(path, config):
    rate = 48_000
    cue = (config["cue_frame"] - 1) * rate // config["fps"]
    count = config["frames"] * rate // config["fps"]
    pcm = array("h")
    for index in range(count):
        t = index / rate
        fade = min(1, t / 0.40, (count - index - 1) / rate / 0.40)
        bed = 0.047 * fade * (math.sin(math.tau * 73.4 * t) + 0.45 * math.sin(math.tau * 110 * t))
        age = (index - cue) / rate
        bell = 0.0
        if age >= 0:
            attack = min(1, age / 0.006)
            bell = 0.44 * attack * math.exp(-3.4 * age) * (
                math.sin(math.tau * 587.33 * age) + 0.33 * math.sin(math.tau * 1174.66 * age)
            )
        pcm.append(round(32767 * (bed + bell)))
    if sys.byteorder != "little":
        pcm.byteswap()
    with wave.open(str(path), "wb") as wav:
        wav.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        wav.writeframes(pcm.tobytes())
    return cue


def verify(probe, config):
    streams = probe["streams"]
    if len(streams) != 2:
        raise ValueError("Expected exactly one video and one audio stream")
    video, audio = streams
    if (video["codec_name"], video["width"], video["height"], video["avg_frame_rate"],
        int(video["nb_read_frames"])) != (
        "h264", config["width"], config["height"], f'{config["fps"]}/1', config["frames"]
    ):
        raise ValueError("Unexpected video stream format or frame count")
    if (audio["codec_name"], audio["sample_rate"]) != ("aac", "48000"):
        raise ValueError("Unexpected audio stream format")
    expected = config["frames"] / config["fps"]
    if any(abs(float(stream["duration"]) - expected) > 1 / config["fps"] for stream in streams):
        raise ValueError("Output streams do not match the expected duration")


def resolve_asset(config, asset_dir):
    if "asset" not in config:
        return None
    if asset_dir is None:
        raise ValueError("The rigged fixture requires --asset-dir")
    lock = json.loads(ASSET_LOCK.read_text())
    asset = (asset_dir / lock["file"]).resolve()
    if hashlib.sha256(asset.read_bytes()).hexdigest() != lock["sha256"]:
        raise ValueError("Rogue.glb does not match the pinned asset checksum")
    return asset


def render(config, output, asset):
    started = time.monotonic()
    tools = {tool: run(tool, "--version" if tool == "blender" else "-version", capture=True)
             .splitlines()[0] for tool in ("blender", "ffmpeg", "ffprobe")}
    inputs = hashlib.sha256(
        json.dumps({"config": config, "blender": tools["blender"]}, sort_keys=True).encode()
        + SCENE.read_bytes()
        + (RIGGED_SCENE.read_bytes() + ASSET_LOCK.read_bytes() if asset else b"")
    ).hexdigest()
    frames_dir = output / "frames" / inputs
    frames_dir.mkdir(parents=True, exist_ok=True)
    config_path = frames_dir / "config.json"
    write_json(config_path, config)
    frame_numbers = range(1, config["frames"] + 1)
    missing = [frame for frame in frame_numbers if not valid_png(
        frames_dir / f"{frame:04d}.png", config["width"], config["height"]
    )]
    print(f"Rendering {len(missing)} frames, reusing {config['frames'] - len(missing)}", flush=True)
    if missing:
        with (output / "blender.log").open("a") as log:
            script = RIGGED_SCENE if asset else SCENE
            scene_args = [str(config_path), str(frames_dir)]
            if asset:
                scene_args.append(str(asset))
            run("blender", "-b", "-noaudio", "--factory-startup", "-t", "3",
                "--python-exit-code", "1", "--python", str(script.resolve()), "--",
                *scene_args, *map(str, missing), log=log)
    if not all(valid_png(frames_dir / f"{frame:04d}.png", config["width"], config["height"])
               for frame in frame_numbers):
        raise ValueError("Render did not produce all expected PNG frames")

    audio = output / "audio.wav"
    cue = soundtrack(audio, config)
    pending = output / ".video.mp4"
    filters = []
    if asset:
        alpha = "alpha='max(0,min(1,min(t/0.35,(2.18-t)/0.55)))'"
        title = (
            "drawtext=font=DejaVu Serif:text=ARJUNA:fontcolor=0xffe3aa:"
            "fontsize=h*0.050:x=(w-tw)/2:y=h*0.119:shadowcolor=black:shadowx=2:shadowy=2:"
        )
        subtitle = (
            "drawtext=font=DejaVu Serif:text=The eye of the bird:fontcolor=white:"
            "fontsize=h*0.022:x=(w-tw)/2:y=h*0.18:"
        )
        filters = ["-vf", f"hqdn3d=2.5:2:3:2.5,{title}{alpha},{subtitle}{alpha}"]
    run("ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
        "-framerate", str(config["fps"]), "-start_number", "1", "-i", str(frames_dir / "%04d.png"),
        "-i", str(audio), "-map", "0:v:0", "-map", "1:a:0", *filters,
        "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(pending))
    probe = json.loads(run("ffprobe", "-v", "error", "-count_frames", "-show_streams",
                           "-of", "json", str(pending), capture=True))
    verify(probe, config)
    run("ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(pending),
        "-map", "0:v", "-map", "0:a", "-f", "null", "-")
    pending.replace(output / "video.mp4")
    write_json(output / "ffprobe.json", probe)
    for frame in sorted({1, 48, config["cue_frame"], config["frames"]}):
        shutil.copyfile(frames_dir / f"{frame:04d}.png", output / f"keyframe-{frame:04d}.png")
    write_json(output / "run-report.json", {
        "tools": tools, "input_digest": inputs, "rendered_frames": missing,
        "reused_frames": config["frames"] - len(missing), "cue_sample_48khz": cue,
        "wall_seconds": round(time.monotonic() - started, 2),
        "video_sha256": hashlib.sha256((output / "video.mp4").read_bytes()).hexdigest(),
    })
    print(output / "video.mp4")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("render",))
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--asset-dir", type=Path)
    args = parser.parse_args()
    try:
        config = validate(args.manifest)
        asset = resolve_asset(config, args.asset_dir)
        output = args.output.resolve()
        output.mkdir(parents=True, exist_ok=True)
        with (output / ".render.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            render(config, output, asset)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Video proof failed: {error}\n")


if __name__ == "__main__":
    main()
