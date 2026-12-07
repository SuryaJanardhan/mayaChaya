# Production studio architecture

mayaChaya targets a complete mythology content studio, from source research through YouTube Shorts and Instagram Reels publishing and performance analysis. The five-second portrait render is the first integration test. Production acceptance requires two distinct 60–90-second episodes through the same pipeline, followed by authorized cross-platform publishing and verified analytics ingestion.

## Authoring, MCP and asset pipeline

- **Research and story.** Keep a source corpus with edition, passage and license metadata. Require source references, invented-dialogue and adaptation annotations, and a storyboard approval record. A configurable LLM proposes episodes, shot beats, dialogue and edits as validated data. Save the accepted proposal and its revisions.
- **Tooling.** Evaluate pinned MCP for Blender for interactive inspection and authoring. Curate Blender skills after version compatibility checks. Expose read-only catalog, source lookup and job status to agents through typed tools if useful. Use narrow job submission and preview tools only against validated inputs. Keep publisher credentials and actions in a separate worker. Blender Python, FFmpeg/FFprobe and the project CLI execute production steps in Cloud or GitHub Actions.
- **Asset registry.** Register versioned rigs, character designs, wardrobes, locations, props, motions, effects, four stable voice profiles, music and Foley. Record license and attribution, restrictions, technical metadata, compatibility and checksums. Keep binary storage separate from Git. An acquisition worker can propose a new asset when the catalog falls short. Validate rights and technical suitability before promoting it for production.
- **Animation and sound.** Compile approved shot instructions into Blender with fixed asset references, skeleton mapping, continuity state, camera framing presets and a shared event timeline. Generate and cache dialogue and visemes before final timing. Use layered audio, captions, normalized mixes and portrait-safe camera composition.

## Execution and recovery

Persist revisioned jobs and stage events across runs. Track source research, storyboard approval, asset resolution, audio, scene compilation, preview, QA, final rendering, export, publication and metrics collection. Each worker receives an input digest and writes a versioned artifact plus a completion record. Use leases for concurrent work, bounded retries for transient failures, cancellation, and shot-level checkpoints. Restarting a run should recover completed frames and avoid publishing twice. Track wall time, storage, errors and quota or cost before scaling.

Use a dashboard for planning, approvals, asset review, preview, failures, publishing status and analytics. Keep durable state and large media in authorized Cloud storage. GitHub Actions can run validation, package jobs and render representative shots using the same CLI. Full episode rendering on hosted runners depends on measured capacity and quotas.

## Publishing

- Generate a hashed release package with verified media, subtitles, titles, captions, provenance, required disclosures and platform-targeted settings. Allow an authorized operator to set channels, cadence, limits and a pause switch. Automate approved releases through a queue using the official YouTube Data API and an eligible Instagram Content Publishing API integration. Verify current account eligibility, scopes, review requirements, media transfer requirements and quotas before enabling either connector.
- Keep separate platform states for queued, uploading, processing, published and failed. Persist upload sessions or remote container/media IDs and reconcile uncertain responses before retrying. Use one release key per episode revision, platform and target account. Log remote IDs and publication URLs. Test connector behavior with fixtures and use an authorized nonpublic or test path where the platform supports it before public automation.
- Require explicit authorization to connect accounts or publish real media. Storyboard and release approvals remain in effect according to the configured publishing policy.

## Analytics and feedback

Pull authorized metrics from YouTube Analytics/Data APIs and Instagram Insights on a schedule. Store raw platform snapshots by post, time and metric definition, then derive views, watch time, retention, engagement and follower or subscriber changes where the account supports them. Record missing or delayed metrics explicitly. Compare episodes at similar post ages within each platform and keep incompatible measurements separate.

Link posts back to episode revisions and creative metadata such as hook, scene pacing, duration and topic. Show performance trends and render-to-publish reliability in the dashboard. Generate hypotheses for future episodes from those records. Route creative changes through the usual planning and approval flow.

## Delivery gates

1. Verify the five-second Cloud proof end to end, including rendering, sound, encoding and shot recovery.
2. Build the reusable asset, story, animation, voice and orchestration layers. Validate two distinct full-length episodes from the same engine with asset reuse and interrupted-run recovery.
3. Verify publishing against authorized accounts. Exercise retries and uncertain responses and prove that repeated jobs don't create duplicate posts.
4. Verify recurring collection against published episode IDs and reconcile available metrics with the platforms. Demonstrate a traceable recommendation from analytics to the next draft storyboard.
