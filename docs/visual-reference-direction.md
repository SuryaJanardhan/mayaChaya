# Visual and workflow reference direction

The two screenshots supplied by the user inform separate production choices. Finn Ardley's post is a workflow lead. The bird_hasflown grid sets the visual bar for an original, painterly Mahabharata treatment using animated 3D characters.

## Workflow reference

The screenshot advertises a Claude + Blender setup with more than 50 systems and names `/finn-x-blender-mcp`. The [public landing page](https://finnardley.com/) asks for the exact X post URL and a follow check before unlocking the matching file. The package was not inspected, installed or executed. A GitHub repository search for the exact skill name returned zero results. The user subsequently supplied the single-file guide. See the [review and adopted techniques](finn-blender-workflow-review.md).

For mayaChaya, the applicable workflow is an interactive Blender MCP for inspection, posing and tool-assisted authoring, plus a checked-in Blender Python CLI for deterministic renders and final output. Compare any third-party skill to the project's actual bottlenecks, which are facial quality, credible movement, garment fit, light and color, and inspection of revisions. [Existing Blender MCP candidate](https://github.com/ahujasid/mcp-for-blender).

## Art direction adapted from the user's grid

| Visible quality in the reference | Choice for mayaChaya |
| --- | --- |
| Strong adult silhouettes, swept dark hair, pronounced facial planes and clear costume edges | Use adult proportions and distinct face shapes. Give Arjuna recognizable hair, practical fitted armor and an asymmetric drape. Use the licensed warrior lead only if the rest pose, face and deformation allow this treatment. Keep the existing MakeHuman asset as the control. |
| Layered folds, cream fabric, dark metal and gold accents | Use real 3D folds or garment layers at the silhouette. Introduce controlled fabric roughness, subdued metal and selective gold. Give each character an independent silhouette and palette. |
| Large warm and cool value shapes, directional highlights and broken edges | Start with Cycles materials and a strong directional key, restrained bounce and designed rim. Group light and shadow into readable shapes. Test masks and subtle painted texture in compositing to support the forms. Reserve the brightest accents for face, leading hand or story prop. |
| Gesture reads at thumbnail size | Block full-body silhouettes, weight transfers, planted feet, hand contact and a clear gaze. Retarget the verified CC0 motions where useful. Refine anticipation, holds, breathing, cloth and hair overlap by hand. |

Use the [user-supplied profile reference](https://www.instagram.com/bird_hasflown/) for visual principles. Character design, composition and motion remain original. The screenshots show stills and cannot establish the references' actual animation cadence or deformation quality.

## Candidate comparison

Run a short adult Arjuna test before another minute-long render. Use the same model, pose, frontal three-quarter camera, rig and motion across all finish entries. Start with a static face close-up and silhouette. Then use four to six seconds of walk, settle, eye focus and a deliberate gesture in 9:16 at 24 fps.

- **A — grounded Cycles.** Natural surface response, soft fill and restrained grading. The control for face and fabric detail.
- **B — graphic lighting.** Stronger value grouping and silhouette emphasis through controlled lights and material response, with restrained outlines only if they improve the read.
- **C — painterly hybrid.** Use the same moving 3D character and interactive objects. Add shot-specific painted material details or depth-aware texture and grading in compositing. Inspect motion to catch sliding or flickering texture.

The reviewer asks one evidence-based question before choosing a finish, such as whether the face and hand still read at phone size through the settle, or whether the painted effect slips across the skin as the head turns. Review a close-up and normal-speed clip under the same export conditions. Choose the best passing result before expanding to the one-minute pipeline. Use the supplied video, if available, to make this movement assessment more specific.

## Uploaded reel analysis

The supplied Arjuna and Shiva reference is approximately 65 seconds, 1280 × 720, 30 fps, with embedded subtitles and AAC audio. Source audio measured −14.2 LUFS integrated and approximately −0.4 dB true peak. The visual analysis used one-second contact sheets over the complete clip and denser sampling around four motion transitions. The uploaded file is a rendered reference, so its creation method and the kind of rig behind it cannot be determined.

| Approximate time | What the frame sequence shows |
| --- | --- |
| 0–9 s | Immediate ember/hand close-up, dialogue and eye-level faces. Cool snowy surroundings contrast with the bright gold action accent. Tight poses cut to wide spatial action. |
| 9–32 s | Broad poses and short bursts of movement alternate with smoke or snow interactions, held faces and a warm flashback. Wide shots clarify spacing and return to close-ups for intent and effort. |
| 32–46 s | Low, vulnerable pose, garland detail, then a reaction close-up and a reveal. Small eye and head changes carry attention while sparks and hair keep the image active. |
| 46–65 s | Wider spatial hierarchy, quieter kneeling and speaking poses, then final close portrait and a wide-scale change. Subtitles carry the exchange while the composition directs attention. |

The next mayaChaya test should apply the shot rhythm and color discipline to original images. Use the adult Arjuna rig, a distinct training-court or hillside layout and practical gold accents on a cool ground layer. Favor shaped facial planes, restrained highlights on the skin, readable drape folds and independent eye, head, hair and fabric timing. The finish baseline is C with restrained painterly surfaces and compositing. Keep A as the physically lit control and B as the simpler graphic-lighting comparison. Hold one readable pose before each quicker movement. For the five-second test, start on a memorable hand or face detail, move to a medium or wider shot for body weight and finish with a reaction close-up. Use original music and sound, and reframe the compositions for the project's 9:16 delivery.
