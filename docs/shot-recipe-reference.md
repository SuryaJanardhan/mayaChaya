# Shot books and the action planner

Reviewed the user-supplied *The Blender Shot Book* (51 prompts, 30 pages) and *The 4K Shot Recipe Library* (40 recipes, 25 pages). The [Scales landing page](https://www.fuckscales.com/) pairs a specific X post with downloadable materials behind an unlock flow. The PDFs are sufficient for this review. No external skill was installed or run.

The most transferable idea is that a shot needs a single visible purpose and a concrete check. *The Blender Shot Book* demonstrates this with a delayed seat in a repeating pattern and an overlay across match cuts. *The 4K Shot Recipe Library* separates staging, motion, lighting and known failure modes. Many examples cover products, explainers or intentionally staged figures. The Mahabharata cast still needs its own mesh, clothing, motion and deformation tests.

## Proposed mayaChaya shot recipes

Define candidate shots after identifying the action the viewer must perceive. Start with these original recipes and test each in our own scene. Durations are defaults at 24 fps.

| Recipe | What it shows | Required assets and action | Camera and acceptance check |
| --- | --- | --- | --- |
| Reaction close-up, 2–3 seconds | Arjuna realizes or decides something | Adult face, controlled eyeline, a head-and-eye action | Keep the eye line prominent through a restrained push. Check that the gaze shift and final hold read at phone size. |
| Contact insert, 1–2 seconds | A hand takes hold of a bow or touches another story prop | Hand controls, prop attachment, tested contact pose | Use a close three-quarter angle with a contrasting background. Inspect the contact frame and its neighbors for separation, penetration and finger readability. This remains unavailable to the production planner until verified on the chosen rig. |
| Geography reveal, 3–5 seconds | The audience understands where Arjuna and his target are | Hero, target, a foreground and a distant layer | Use a short lateral move. Foreground should move more than the distant layer, with no slipping edges or obscured eyeline. Keep foreground and hero interaction in 3D. |
| Character asset turntable | The team can approve or repair a character before assigning a shot | Neutral pose, wardrobe, back-side detail, facial close-up | Check front, three-quarter and profile plus a rear angle under consistent lighting. Inspect hair, clothing gaps, material consistency and the silhouette. This is a review scene. |

## Planner and Blender integration

A future shot-catalog entry should carry an ID, audience intent, required asset and action IDs, camera, frame bounds and explicit pass checks. The LLM first chooses the intent and approved action. It then selects a supported recipe and places the camera around the planned performance. The validator rejects incompatible or missing asset/action IDs. Blender compiles the saved plan, renders representative frames and produces preview playback. Review can request a specific frame or motion correction before the final render.

The current compiler implements the action timeline. Camera recipes in this note are design inputs awaiting implementation, with no new render or MCP dependency. Keep 9:16 composition, 24 fps and the project's measured Cloud render budget. Use the uploaded visual reference to judge the art direction and the short rest-to-gesture motion test to judge execution.
