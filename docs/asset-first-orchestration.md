# Asset-first action planning

Begin with what the audience needs to see: the character's intent, the action and its consequence. Use the existing brief and reference analysis to establish the adult, painterly Mahabharata look. Develop distinct faces, silhouettes, costumes and props in reusable Blender libraries. Assemble scenes after the required assets can support the intended performance.

## Responsibilities

- The LLM is the action planner. Give it a scene intent, character/prop catalog, action descriptions, frame counts and validated constraints. It selects available IDs and times them in structured data. A missing action calls for asset or animation work.
- Orchestration validates the plan and dispatches the versioned Blender compiler. Feed pose checks, preview observations and errors back to planning. Blender MCP is an optional authoring interface.
- Blender owns the geometry, materials, armature, action playback, scene state and rendering. Keep the approved timeline and reproducible inputs outside chat memory. User storyboard approval still precedes episode production.

## First reusable library

The adult Arjuna library separates the asset-marked hero collection and bow. It reuses the pinned MakeHuman body, rig and weights. New original details include tone and roughness variation on bronze, cloth and leather, shoulder straps, a clasp inset and tapered hair strands. The bow is a separate prop. Head details and eye parts follow the rig. Studio cameras and lights are created only for review renders.

The [catalog](../assets/hero-catalog.json) publishes two currently available actions, quiet hold and focus right. The sourced walk and bow clips still need retargeting and contact/garment verification. The prototype handles one actor at 24 FPS and non-overlapping actions. It has no model API integration yet.

## Reproduce

From the repository root, with the adult Blender look built as described in [Arjuna look review](arjuna-look-review.md):

```sh
out=/workspace/mayachaya-hero-assets
blender -b /workspace/mayachaya-arjuna-look/final/arjuna-look.blend -t 2 \
  --python-exit-code 1 --python scripts/build_arjuna_asset.py -- --output "$out"
python3 -m mayachaya.action_plan examples/asset-action-plan.json
blender -b -t 1 --python-exit-code 1 --python scripts/apply_asset_action_plan.py -- \
  --plan examples/asset-action-plan.json --library "$out" \
  --output "$out/compiled-action-test.blend"
```

The asset build writes the reusable library and two look-review PNGs. The compile example shows a pause followed by a head-and-eye turn. The compiler appends only the requested collection and selected Blender Actions. Evaluate the hero at silhouette and close-up scale, then develop body and cloth deformation, locomotion and hand contact before a full-body scene comparison.

Verified in Blender 4.3.2 by reopening the compiled scene. Its two action strips land at the cataloged intervals, the head turns toward the character's right, and the attached hair moves with the head. The plan validator rejected unknown assets/actions, overlaps, invalid frame rate, timeline overflow and unexpected command fields. Look review still shows a simplified face and garment silhouette. Production-quality deformation, retargeting and a live LLM integration remain open.

See the [shot recipe review](shot-recipe-reference.md) for the proposed camera catalog and per-shot checks. These recipes extend the planning direction after the character and actions are approved.

## Local reproduction, 2026-12-08

The owner authorized local terminal work. With Blender 4.3.2 installed, the transferred Cloud source scene at `cloud/mayachaya-arjuna-look/final/arjuna-look.blend` produced the hero library and two review PNGs. The action-plan validator passed, and the compiler saved `compiled-action-test.blend`. The outputs are stored outside Git at `cloud/local-hero-assets/`.

```sh
blender -b cloud/mayachaya-arjuna-look/final/arjuna-look.blend -t 2 \
  --python-exit-code 1 --python scripts/build_arjuna_asset.py -- \
  --output cloud/local-hero-assets
python3 -m mayachaya.action_plan examples/asset-action-plan.json
blender -b -t 1 --python-exit-code 1 --python scripts/apply_asset_action_plan.py -- \
  --plan examples/asset-action-plan.json --library cloud/local-hero-assets \
  --output cloud/local-hero-assets/compiled-action-test.blend
```

This verifies only the cataloged quiet hold and head/eye focus actions. The CC0 formal walk imported on a 66-bone armature, while the adult Arjuna library has 163 bones. Retarget and inspect planted feet, body weight, garment clearance and hand contact before attempting the A/B/C motion test. The verified Blender 4.3.2 binary is installed at `/media/surya/windows/mayaChaya-tools/blender-4.3.2-linux-x64/blender`; generated outputs remain local under `cloud/local-hero-assets/`.
