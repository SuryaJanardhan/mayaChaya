# Phase 0 studio assessment

Research and Cloud inspection completed on 7 December 2026. The next milestone is a five-second production proof. Installation and implementation require approval under the project brief.

## Environment inspected

| Item | Observed in the Codex Cloud instance |
| --- | --- |
| Workspace | `/workspace/mayaChaya`, Git branch `main`, starting revision `88fc414`, README-only |
| Operating system and CPU | Debian 13.7 (trixie), three visible AMD EPYC 7763 CPUs |
| Memory and storage | 9.7 GiB RAM, no swap, 7.5 GiB available on the workspace overlay at inspection |
| GPU | No NVIDIA or DRM device nodes observed, and `nvidia-smi` unavailable |
| Installed tools | Blender 4.3.2, Python 3.12.14, FFmpeg and FFprobe 7.1.5, Git 2.56.1, Node 24.22.3, npm 11.19.1, uv 0.13.9 |
| Blender | Background startup succeeded and the default scene reported `BLENDER_EEVEE_NEXT` |
| Agent and MCP | Antigravity executable absent from the Cloud PATH. Workspace `.agents` and `.codex` listings were empty. Live Antigravity-to-Blender and MCP tool calls remain unverified. |

All commands and files used for this assessment were in Cloud or GitHub. The brief's Linux i5-11320H, RTX 2050 with 4 GB VRAM, 16 GB RAM and 512 GB SSD are design targets supplied by the user. Laptop software, drivers, available disk and actual performance are unverified. Work will continue in Cloud and GitHub.

### Cloud render smoke test

The factory scene at 160 × 90 timed out after 35 seconds under EEVEE and reported `EGL_BAD_MATCH`. CPU Cycles first failed because this build lacks OpenImageDenoise. A retry with CPU rendering, denoising disabled, two threads and two samples wrote a PNG. Blender reported 0.22 seconds including image save on that simple scene. FFmpeg encoded 24 copies as a one-second H.264 MP4 and FFprobe confirmed 160 × 90 and 24 frames. This verifies image rendering and encoding on the selected Cloud build. Animation quality, production throughput, audio and visual review remain pending.

## Candidate comparison

Reviewed each GitHub project's metadata, root tree, README and available license text through the GitHub API. The dates are the last push reported by GitHub. The feature descriptions reflect upstream documentation and visible implementation structure. Installation, end-to-end compatibility, regression quality and commercial rights for separately distributed assets or checkpoints require their own checks before adoption.

| Candidate | Evidence and compatibility | Decision |
| --- | --- | --- |
| [MCP for Blender](https://github.com/ahujasid/mcp-for-blender) | 2026-12-04. Add-on, stdio server and tests. Upstream documents scene inspection, object operations, viewport screenshots and Blender Python execution, with explicit Antigravity configuration. GPL-3.0-or-later from 2.4.0, MIT through 2.3.4. | Select one pinned release for interactive use. Run separately on loopback and smoke-test the chosen release against installed Blender before depending on it. |
| [arjun988/blender-skills](https://github.com/arjun988/blender-skills) | 2026-11-06, MIT. Broad role and workflow guidance including animation, rigging, materials and QA. Visible packaging targets Claude and Cursor. No verified Antigravity installation. | Reference individual reviewed instructions as needed. Skip collection installation. |
| [EL4CTEO/blender-skills](https://github.com/EL4CTEO/blender-skills) | 2026-12-04, MIT. Discrete modeling, animation and rendering skills, test directories and Gemini CLI support. Upstream requires Blender 5.2 LTS or newer. Antigravity loading remains unverified. | Preferred narrow skill source after a compatible Blender and supported client are available. Skip installation on Cloud 4.3.2. |
| [anim-studio](https://github.com/DvaitAI-tech/anim-studio) | 2026-06-30, MIT code and docs. Character and scene descriptors, catalog, Blender build/render scripts and proof workflow. Windows-oriented examples and Blender 4.5+ requirement. README lists lip-sync as pending. Assets carry separate licenses. | Reference the proof and catalog. Avoid wholesale adoption for the first shot. |
| [Smoothie](https://github.com/danromik/smoothie) | 2026-04-15, GPL-3.0-or-later. Blender add-on with reusable Python snippets and a prompt-to-code workflow. Blender 5.1+, Claude Agent SDK and interactive code review are part of the design. | Skip as foundation. Its authoring workflow introduces a second agent stack and has a different execution model. |
| [blender-agent](https://github.com/hotspoons/blender-agent) | 2026-09-29. Add-on, MCP, chat client and test tree. Supports local model paths and HTTP MCP, with bundled-Python/deployment setup. GitHub reported no license and its license endpoint returned 404. | Reference only. Code reuse requires verified permission. |
| [Screenplay to Animatic](https://github.com/nishit47/Blender-Pre-vis-Pipeline---Screenplay-to-Animatic) | 2026-09-26. Screenplay parser, environment builder, camera pass and Gemini API adapter. Documents Blender 4.4+ and manual scene adjustments. No license verified. | Reference documentation for staging and camera sequencing. Skip code reuse and a required hosted LLM. |
| [Blendy](https://github.com/Ut8v/blendy) | 2026-09-04, MIT. Versioned shot/character/sequence specs, deterministic compiler, NLA, lip-sync hooks, continuity checks, rendering and test suites. Requires Blender 5.1+ and Python 3.13 for full use. | Best generalized reference. Port only useful, reviewed MIT code with notices after API checks. Keep the first proof compatible with the installed Blender where practical. |
| [RiggerMortis](https://github.com/xenoaitham/riggermortis) | 2026-10-03, MIT. Pure-Python core and Blender add-on for skeleton mapping, poses and retargeting. Upstream cites 4.2+ for the add-on and 5.1 for validation. Foot-lock demonstrations include synthetic motion, with real-clip limitations documented. | Evaluate mapping and action retargeting later using the project's actual rigs. |
| [Mixamo](https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html) | Adobe describes free access with an Adobe ID and royalty-free use in commercial projects. Hosted auto-rigging and motion for bipedal humanoids. Project-use terms require separate review before distributing raw source assets. | Optional operator-assisted source. Keep the proof free of a mandatory hosted login. |
| [Mesh2Motion](https://mesh2motion.org/) | [Source](https://github.com/Mesh2Motion/mesh2motion-app) pushed 2026-11-29. Upstream site states MIT for application code and CC0 for its animation library. Web-based auto-rigging, motion and FBX/GLB export. Imported meshes keep their own terms. | First motion-source candidate. Test one export and confirm rig axes, scale, looping and foot contact before adopting. |
| [Hunyuan3D-2](https://github.com/Tencent-Hunyuan/Hunyuan3D-2) | 2025-10-28, custom Tencent community license with territorial and usage terms. Upstream cites 6 GB VRAM for shape and 16 GB total for shape plus texture. | Defer. The baseline exceeds the 4 GB design target and Cloud exposes no GPU. Use cleared existing meshes. |
| [GPT-SoVITS](https://github.com/RVC-Boss/GPT-SoVITS) | 2026-11-11, MIT repository. Reference-conditioned inference, CPU option, multiple environment paths and larger dependency/model footprint. Voice reference and checkpoint rights require separate checks. | Later benchmark if simple voices fail the delivery tests. |
| [Chatterbox](https://github.com/resemble-ai/chatterbox) | 2026-11-04, MIT repository. README describes Nano 110M with CPU inference and Turbo 350M with paralinguistic tags. README also describes the project as unsupported, even though GitHub's archive flag is off. | Benchmark Nano on CPU as an expressive alternative, subject to checkpoint and reference rights. |
| [Kokoro](https://github.com/hexgrad/kokoro) | 2025-08-06, Apache-2.0 repo. Upstream describes Apache-licensed 82M weights and English voice presets. Explicit emotion control remains to be demonstrated. | CPU-first baseline for voice consistency and pronunciation. Compare naturalness and delivery before approving permanent voices. |
| [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS) | 2026-03-17, Apache-2.0 repository. 0.6B and 1.7B families, with model-dependent voice and style controls. PyTorch and model weights add memory and storage pressure. | Benchmark small model only if needed. Check exact variant capabilities, weight terms and peak memory. |
| [Rhubarb Lip Sync](https://github.com/DanielSWolf/rhubarb-lip-sync) | 2026-06-16. MIT application plus separate permissive third-party notices. English recognition, optional transcript and timed mouth cues. 3D rigs require their own cue-to-shape map. | Use as a later subprocess candidate and test timing on English dialogue with Sanskrit names. |

## Recommended architecture

Keep one Python workspace with an offline-capable Blender runner. Use JSON Schema or typed Python validation for contracts, SQLite once persistent jobs or inventory are needed, FFmpeg/FFprobe for encoding and verification, and local files for versioned assets and frame caches. Add a loopback FastAPI dashboard once the CLI can produce a repeatable shot. React/TypeScript can wait until the approval and monitoring views justify it.

Use a human or an existing authorized agent to prepare creative inputs. The compiler accepts validated shot data and approved asset IDs. Model inference and any external creative tools are optional adapters. The default production path needs no recurring paid service. Track connectivity, existing limits and electricity separately.

```mermaid
flowchart LR
    A[Topic and source passages] --> B[Screenplay and storyboard]
    B --> C[User approval]
    C --> D[Validate and resolve assets]
    E[(Versioned asset catalog and state)] <--> D
    D --> F[Dialogue audio and timing]
    F --> G[Deterministic Blender compiler]
    G --> H[Keyframes and preview]
    H --> I[Timing, framing and visual checks]
    I -->|Bounded shot correction| G
    I -->|Accepted| J[Render image frames]
    J --> K[FFmpeg mix, subtitles and export]
    K --> L[Publishing package]
```

Treat the approved storyboard, asset versions, renderer settings and seed as a reproducible manifest. A shot consumes explicit initial state and records its output state. Key a cached frame by shot and input digest, write outputs atomically, and resume from verified frames. A shared event timeline drives animation, impact effects and audio. Use separate portrait and landscape camera presets in the same scene. Synthesize dialogue before final timing so animation and mouth cues use actual line lengths.

For the long-term catalog, pin character rigs, voice profiles, costume states and asset versions. Record commercial rights and attribution per asset. Track epic, edition, passage, tradition, adaptation and invented dialogue in the creative record. Prepare captions and publishing metadata locally. Platform publishing remains disabled and current rules must be checked before any integration.

## Dependency and verification plan

1. Use existing Cloud Blender, FFmpeg and Python for the initial proof. Request approval before downloads or installation. If EEVEE cannot render reliably on this Cloud instance, measure CPU Cycles for the proof and preserve an EEVEE profile for suitable hardware.
2. After approval, pin a verified MCP for Blender release and independently check the release artifact, package metadata and add-on compatibility. Upstream's package command is `uvx mcp-for-blender`. Prefer hand-configuring the pinned package over executing upstream setup scripts. The published Antigravity JSON uses `mcpServers`, a `command` of `uvx`, package argument `mcp-for-blender`, and `BLENDER_HOST=localhost` with `BLENDER_PORT=9876`. The user has restricted work to Cloud and GitHub. Antigravity verification depends on a supported client becoming available in Cloud. The headless proof needs no live client.
3. Verify the add-on through a loopback-only client if installed and approved. Test connect, scene inspect, harmless Python, object edit, asset import, animation, camera and viewport preview individually. Separately run headless frame rendering, encode with FFmpeg, check with FFprobe and visually review representative frames plus playback. Avoid public exposure of MCP and arbitrary Python execution.
4. Start with Python's standard library and the installed CLI tools. Add validated dependencies to an isolated, pinned environment only when used. Add one vetted rigged model, one compatible motion clip and cleared sound effects. For each, record original URL, license text, attribution, version and local checksum. Keep large binaries and generated frames out of Git.
5. Defer voice downloads, rigging suites, database and dashboard dependencies until their milestone. Benchmark Kokoro and an expressive fallback with the same English prompts and Sanskrit-name list, recording peak memory, time and listening notes. Keep profiles stable and use original or authorized voice references.

## Feasibility, storage and render estimates

At 24 FPS, five seconds is 120 frames and 60–90 seconds is 1,440–2,160 frames. The times below are planning scenarios from arithmetic. They exclude authoring, preview, audio processing and retries.

| Measured steady-state rate if achieved | Five seconds | 60 seconds | 90 seconds |
| --- | ---: | ---: | ---: |
| 1 s/frame | 2 min | 24 min | 36 min |
| 3 s/frame | 6 min | 72 min | 108 min |
| 10 s/frame | 20 min | 4 hr | 6 hr |
| 30 s/frame | 1 hr | 12 hr | 18 hr |

As a sizing assumption, compressed 720 × 1280 PNGs at 0.25–1.0 MiB/frame require 30–120 MiB for the proof and about 0.35–2.11 GiB for a 60–90-second sequence. A second framing may roughly double frame storage. A 4–8 Mb/s encode is roughly 30–90 MB for 60–90 seconds, plus audio and container overhead. Reserve about 2 GiB for the proof and initially plan 5–10 GiB scratch per episode on a machine with adequate capacity. Catalog and voice weights are additional and should be budgeted from actual files. The observed 7.5 GiB Cloud workspace cannot comfortably hold the upper estimate plus a growing catalog.

Use one render/inference job at a time, initially 360 × 640 preview and 720 × 1280 delivery at 24 FPS, instancing, modest light/shadow counts, resized textures and restrained transparency. Benchmark representative frames at both resolutions and review framing and visual quality before choosing settings. Record cold/warm wall time, peak RSS, GPU memory and power when exposed, output bytes, failures, retries and preparation time. Estimate electricity only from measured or explicitly assumed watts times hours divided by 1,000. Cloud smoke tests cannot establish laptop throughput or VRAM headroom.

## Risks and controls

| Risk | Control |
| --- | --- |
| No exposed Cloud GPU and version gaps | Measure Cloud rendering first. Separate headless compilation from interactive tooling and retain independently pinned versions. Use a bounded proof before attempting a full episode. |
| Raw assets, pretrained voices and epic translations carry distinct rights | Require item-level allowed use, attribution and provenance. Use cleared art and texts only. Store licensed source identifiers and distinguish quotation from invented dialogue. |
| Retargeting artifacts and inter-character timing | Standardize units, orientation and rig mapping. Fix contacts and weapons to the rig. Author shared contact/impact events and inspect keyframes and the complete preview. |
| Plausible but broken scene instructions | Validate inputs against typed contracts. Give Blender only deterministic supported actions. Bound corrections per shot and report any unresolved failure. |
| Long jobs, disk pressure and partial exports | Check capacity before render. Persist completed frame IDs and hashes, bound retries, and verify the final export. Keep generated media out of Git. |
| Emotion and Sanskrit pronunciation | Compare models and approved voices using the same test lines. Keep pronunciation overrides and use stable character-to-voice assignments. |
| Aspect ratio and repetitive content | Review portrait framing at authoring time, retain separate wide camera framing and subtitle safe areas, and track topic and treatment across episodes. |

## Roadmap and exit gates

| Phase | Exit gate |
| --- | --- |
| 0. Research and setup | Inspection and candidate report committed. Approval precedes changes. Verify the required Cloud execution capabilities before calling setup complete. |
| 1. Five-second production proof | Repeatable playable output with an imported rig, motion, camera, lighting and synchronized sound. |
| 2. Asset foundation | Two approved versioned characters, simple motion library and one reusable battleground with cleared assets and reference renders. |
| 3. Combat MVP | One ten-second Arjuna/Karna shot sequence with coordinated action and reactions on a shared timeline, effects and camera checks. |
| 4. Voice and sound | Four approved repeatable English voice profiles, timed cues, pronunciation and audio-mix verification. |
| 5. Generalized engine | Validated storyboard produces multiple shots with continuity, deterministic compilation and shot-level regeneration. |
| 6. Dashboard and orchestration | Local storyboard editing and approval, asset browsing, job monitoring, restart/resume and preview/export. |
| 7. First full episode | One approved, source-attributed 60–90-second portrait export, with independent wide reframing verified. |
| 8. Repeatability | A different episode using the same engine and existing assets. Record operator time, reused and new assets, retries and rendering metrics. |
| 9. Channel readiness | Export package with captions, thumbnail, metadata, attribution and episode history. Verify platform requirements before proposing automated publishing. |

## Acceptance criteria for the first five-second animation

- One documented CLI workflow compiles the same shot manifest and pinned inputs into a Blender scene and 120 consecutive frames at 24 FPS. On a rerun, record matching manifest/input hashes and frame indexes. Binary-identical pixels across different renderers are outside this gate.
- The proof uses one provenance-checked imported rig, at least one compatible motion clip, one intentional camera move, a readable lit composition and one visibly timed action. Inspect sampled frames at the beginning, action and end and review full playback for clipping, foot sliding, missing textures and unintended intersections.
- Produce a portrait preview at 360 × 640 and a 720 × 1280 portrait MP4 with H.264 video and AAC audio. Verify 120 frames, 24 FPS and a video duration of 5.00 seconds within one frame using FFprobe. Verify an audible cue within one frame of the authored action and no audio clipping.
- Delete or withhold one disposable frame during a resume verification. Rebuild that frame and confirm intact frame files remain cached, then re-encode and verify completeness.
- Record renderer, tool versions, wall time, peak RAM if available, frame directory size and all asset rights. Stop and report if the Cloud renderer or asset approval prevents the end-to-end proof. A proof must be visually reviewed before advancing.
