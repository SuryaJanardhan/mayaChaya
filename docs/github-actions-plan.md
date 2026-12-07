# GitHub Actions execution plan

The rendering pipeline should run from the same headless CLI in Cloud and on a GitHub Actions Linux runner. The Actions workflow is a thin wrapper over versioned project commands. The first target is the five-second proof, followed by a measured decision on full episode rendering.

## Workflow boundaries

| Stage | Input and output | Execution |
| --- | --- | --- |
| Optional planning | Topic, source references and catalog summary → storyboard JSON | A configurable LLM call or a human author. Validate the proposal against the schema and require human approval. Store the approved manifest with a content hash. |
| Validate | Approved manifest, asset lock and render profile → checked build inputs | Deterministic validation. Reject unknown assets, unsupported actions, timing errors and checksum mismatches. |
| Compile and render | Checked inputs → numbered PNG frames and audio cues | Blender background mode with versioned Python, pinned assets, explicit seeds and CPU Cycles for the initial runner. Reuse prebuilt dialogue and sound files. |
| Assemble and verify | Frames and audio → MP4, probe report and run metadata | FFmpeg and FFprobe. Check frame coverage, format, duration and audio. Upload the proof as an Actions artifact in an authorized run. |

MCP, Antigravity, Claude and the dashboard are optional authoring tools. The render job requires no model credentials or agent session. Model output is data and cannot supply executable scripts or shell arguments. Creative revisions require a newly approved manifest. A render retry uses the same approved input. Capture Blender, FFmpeg and runner versions with input hashes. Expect reproducible timing, scene intent and output constraints. Exact pixels can vary across tool builds and machines.

## Rollout

1. Prove the headless CLI in Cloud using a checked-in example manifest with approved asset references. Use CPU Cycles because Cloud EEVEE did not pass its smoke check.
2. After implementation approval, add a manually triggered Actions workflow that runs the same proof with pinned tool versions and uploads its MP4 and validation report. Keep asset availability, licensing, runner limits, artifact retention and billing in view. The workflow cannot run on GitHub until its files and inputs are available there and the owner authorizes running it. Current work stays in local Cloud commits.
3. Measure time per frame, full job wall time, asset setup time and output storage on a representative shot. Keep full-resolution episodes out of ordinary CI until those results show the workload fits within runner and cost limits. If needed, render by shot or frame range with verified manifests and checksums, then assemble in a separate job. Use an authorized Cloud rendering runner only if the hosted runner proves unsuitable.

The first Actions acceptance gate is a playable five-second portrait MP4 with 120 frames at 24 FPS, verified audio, and an uploaded FFprobe report. Re-run the same approved manifest with the LLM disabled and check that both runs pass the same output checks.
