# mayaChaya handoff

Start here with [workspace instructions](../AGENTS.md). This file records where to resume. The [original brief](project-brief.md) provides the full product requirements. The [Phase 0 assessment](phase-0-assessment.md) has the evaluation, source links, architecture, estimates and milestones. Follow the workspace instructions for Cloud-only access and local commits wherever the historical brief differs.

## Current state

- The project is a local-first mythology animation studio. It should turn an approved storyboard into consistent character animation, synchronized sound and a 60–90-second social video. The first deliverable is a five-second portrait proof.
- Phase 0 research and Cloud renderer smoke checks are documented. The video proof CLI and Arjuna iteration are implemented and verified at 720 × 1280, 24 fps, and 120 frames, with a frame recovery check. The next visual-quality milestone is a deliberately authored Mahabharata cast. See the [video proof results](video-proof-results.md) for status and verification. No installations, model downloads or publishing have started.
- The Cloud checkout was `/workspace/mayaChaya`. Research is in local commit `a70615a`. Run `git status --short --branch` and `git log -5 --oneline` when resuming. Commit future progress to the Cloud checkout only.
- Observed Cloud tools were Blender 4.3.2, FFmpeg/FFprobe 7.1.5 and Python 3.12.14. The Cloud exposed no GPU. EEVEE timed out with an EGL error. CPU Cycles rendered one 160 × 90 default-scene frame with denoising disabled. FFmpeg encoded a 24-frame H.264 smoke clip. These checks did not cover rigged animation, audio synchronization or production performance. Recheck tools if the environment changes.

The [production architecture](production-architecture.md) defines the full studio scope, including MCP, versioned assets, automated YouTube and Instagram publishing, and feedback from analytics. The five-second target is an integration test on the path to that full system.

The current milestone is only the video output. Creative direction is recognizable, stylized Mahabharata heroes. The current shot is an Arjuna-inspired test of focus using an attributed, customized rigged character. Follow the [step-by-step video proof plan](video-proof-plan.md). Publishing and analytics remain planned.

Use the [one-minute quality pipeline](one-minute-quality-pipeline.md) for recurring A/B/C comparisons and independent review.

## Current asset direction

The owner requested a real animated moment built from downloadable open-source 3D assets. The current local proof uses the CC0 Quaternius Ranger with included run, bow-draw and bow-shoot actions, in a moving 3D courtyard shot. A five-second, 120-frame MP4 with a target hit and original sound cue is ready at [the review clip](../previews/ranger-moment.mp4). See [animated archer moment](ranger-moment.md) and the [source lock](../assets/ranger-source.lock.json). It is a motion stand-in, not an approved Arjuna design; review the MP4 and official archive before production adoption. The next visual milestone is a stronger adult character and art direction while preserving this verified action pipeline.

The owner authorized local terminal work for this project on 2026-12-08; browser-based Cloud work remains in Cloud. Blender 4.3.2 was run locally from a checksum-verified installation at `/media/surya/windows/mayaChaya-tools/blender-4.3.2-linux-x64/blender`. The existing adult Arjuna look built a reusable hero library, silhouette and focus review images, and a compiled two-action scene. Local outputs are under `cloud/local-hero-assets/` and are not committed. `python3 -m mayachaya.action_plan examples/asset-action-plan.json` passed with 2 actions over 72 frames. The Blender asset build and action compiler completed without errors. Visual review: the adult silhouette is readable, but the face and garment forms are still simplified. The sourced formal walk imports with a 66-bone armature; the hero library uses 163 bones. Retargeting, foot contact, hand gesture, and the A/B/C five-second motion comparison remain unverified. See [asset-first action planning](asset-first-orchestration.md) for local reproduction.

The user prioritizes building strong assets before staging moments. See [asset-first action planning](asset-first-orchestration.md) for the reusable adult Arjuna library and the catalog-to-Blender action compiler.

The user supplied new reference images. Use the [visual reference direction](visual-reference-direction.md) for adult painterly realism, Blender workflow research and the next A/B/C motion test.

See [royal character sourcing](royal-character-sourcing.md) for adult warrior candidates, download status and verified CC0 Blender motion clips.

A one-minute adult Arjuna adaptation is built and verified. See the [one-minute film report](arjuna-minute.md) for output, checks and reproduction. The user rejected childish or chibi proportions. Follow the [adult character and motion plan](character-production-plan.md) and use the [Arjuna look review](arjuna-look-review.md) for the visual approval gate before building out the cast. The old KayKit shot remains a pipeline test. Rejected chibi asset experiments are outside the repo under `/workspace/mayachaya-cast`.

## Implementation order

1. After the project owner approves implementation, build a small headless Blender and FFmpeg workflow using installed tools. Resolve one commercially cleared rig and compatible movement, add an intentional camera move and light, and put one sound cue on the authored action event. Record provenance before importing assets. Get separate approval if a step requires installation or a large download.
2. Render 120 frames at 24 FPS. Review a 360 × 640 portrait preview, then verify a five-second 720 × 1280 H.264/AAC export. Inspect framing and motion over playback, check the audio cue within one frame, and demonstrate recovery of one missing frame. Record renderer and measured time, memory when available, output size and license information.
3. Make the same headless proof runnable from GitHub Actions using the [execution plan](github-actions-plan.md). Verify it on a hosted runner when the workflow is available there and the owner authorizes the run. Use the proof to choose what to generalize. Add a versioned asset catalog, persistent character state, coordinated combat templates and voices in the roadmap order. Keep Blender execution deterministic and use MCP only for interactive work when available. Build the dashboard after the command-line path works.
4. At each milestone, update this file and commit the workspace changes plus supporting findings, test commands, observed results, remaining gaps and the next action. Keep media, caches, credentials and large binaries out of commits.

## Switching agents

Open the same authorized Cloud checkout in the new agent, or restore a complete Git bundle into an authorized Cloud workspace. A fresh remote clone only contains the remote history, so it will omit Cloud-only commits. Claude Code can load the root `CLAUDE.md`. In Antigravity or any other agent, start with this instruction:

> Read AGENTS.md and docs/HANDOFF.md. Check the current branch and recent commits. Use only the authorized Cloud workspace, keep commits local, and follow the approval gates. Continue from the first unfinished milestone and update the handoff with verified results.
