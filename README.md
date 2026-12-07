# mayaChaya

Local-first mythology animation studio.

[Phase 0 assessment](docs/phase-0-assessment.md)

Start a new agent session with the [project handoff](docs/HANDOFF.md) and [workspace instructions](AGENTS.md). The [original brief](docs/project-brief.md) records the full project requirements.

## Run the Cloud video proof

Requires Python 3.12, Blender 4.3 and FFmpeg/FFprobe with H.264 and AAC support.

```sh
python3 -m mayachaya render --manifest examples/video-proof.json --output /workspace/mayachaya-video-proof
```

The output directory receives the MP4, keyframes, FFprobe data, render log and run report. Run the same command to reuse verified PNGs. The fixture uses original Blender geometry, articulated transform pivots and synthesized audio, with no separate asset downloads.

### Arjuna-inspired fixture

Place the pinned KayKit asset from `assets/arjuna-base.lock.json` in the Cloud asset directory. The runner verifies the checksum and works offline after the asset is staged.

```sh
python3 -m mayachaya render --manifest examples/video-proof-arjuna.json \
  --asset-dir /workspace/mayachaya-assets --output /workspace/mayachaya-video-arjuna
```
