# Modular Long-Form Pipeline (`pipeline/`)

Four decoupled services designed so heavy TTS + video rendering runs **locally**, finished videos are queued in **Cloudflare R2** (10 GB free, 0 egress, no 50 MB cap), and **GitHub Actions** only pulls 1 video at a time to push to YouTube + email you.

## Modules
1. `script_gen/generate_script.py` — Generates Nihar-Explains-style `episode.json` (4–6s beats, hook, math/source cues, description, tags).
2. `audio_gen/generate_audio.py` — Runs local voice cloning (`chatterbox`, `qwen_local`, `edge_tts`, or `mock`), mixes ducked BGM, outputs `audio.wav` + `timestamps.json` + `captions.srt`.
3. `video_gen/render_video.py` + `copyright_check.py` — Enforces license/provenance checks, renders editorial data/source cards + video via FFmpeg, and optionally uploads to R2 (`--upload-r2`).
4. `yt_pusher/push_from_r2.py` — Pulls 1 queued episode from R2 `queue/<id>/`, uploads video + `captions.srt` to YouTube (`videos.insert` + `captions.insert`), moves to `published/<id>/`, and emails you.

## Quick Local Run
```bash
python3 pipeline/script_gen/generate_script.py --topic "EV Battery Math" --language en --out out/ep1/episode.json
python3 pipeline/audio_gen/generate_audio.py --episode out/ep1/episode.json --out-dir out/ep1/audio --engine mock
python3 pipeline/video_gen/render_video.py --episode out/ep1/episode.json --audio-dir out/ep1/audio --out-dir out/ep1/video
python3 pipeline/yt_pusher/push_from_r2.py --local-dir out/ep1/video --dry-run
```

## GitHub Actions Secrets Required (`.github/workflows/yt-push.yml`)
- `R2_ENDPOINT_URL`, `R2_BUCKET`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`
- `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`
- `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASS`, `SMTP_FROM`, `SMTP_TO`
