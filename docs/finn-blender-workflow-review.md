# Finn × Blender MCP workflow review

Reviewed the user-provided `finn-x-blender-mcp.md` as reference material. Its SHA-256 is `7845ca465fc3ffa0034cc10bcff633cd088ab7fe586c76dc2b566e5786e21e90`. The file combines a Blender MCP guide, tested and proposed shot recipes, a troubleshooting handbook, and a separate cutout-animation studio with Three.js and Remotion code. No code from the upload was executed or added to the project. The dependency license metadata does not establish redistribution terms for the entire uploaded bundle.

## Techniques to adopt

- **Choose a hero frame before production.** Write down what the viewer should see, what moves, where the light comes from, and how the shot ends. Compare start, middle and end frames when framing or posing changes. For mayaChaya, use the same adult Arjuna rig and neutral camera for the studio comparison so grading, lighting and materials are judged together.
- **Fix the image in a useful order.** Establish composition and silhouette, then light direction, material response, depth and finish. Apply the three candidate finishes after the base pose and contact read. Use restrained key, rim and fill, a foreground/background separation test, and localized haze only if it earns its render cost.
- **Give the motion anticipation and follow-through.** Block weight transfer before the lead foot moves, settle at the destination, lead a head turn with the eyes and let the cloth settle shortly after the body. Test hands and props throughout their contact range. These principles support the verified Mesh2Motion clips after retargeting and cleanup.
- **Keep the review measurable.** Time representative frames, inspect the first few outputs, and review the complete test clip plus a contact sheet at roughly half-second intervals. For video references, measure cuts separately from camera movement and inspect suspected cuts manually.
- **Separate authoring and rendering.** Agent-assisted Blender inspection can iterate on a saved scene. Production uses the reproducible headless CLI, render frames and FFmpeg already in this repo. The reference guide's Higgsfield, 4K/30 fps and local Downloads defaults are specific to that workflow. mayaChaya remains Cloud-only at 9:16 and 24 fps, with no paid services.

The guide's own troubleshooting section identifies realistic human performance as outside the scope of its shortcut recipes. We still need a proper adult character rig, licensed motion or reference, retargeting and manual cleanup. The example prompts and cutout code cannot stand in for those assets.

## Next proof

Build one five-second, 120-frame 3D test. Arjuna walks for roughly two seconds, settles, locates the target with his eyes and makes a small hand gesture. Use a front three-quarter camera with one restrained push. Render contact poses at the start, first planted step, settle and gesture. Use the same performance for A (grounded Cycles), B (stronger graphic lighting) and C (painterly materials and compositing). Keep the face and hand readable in each version. Start with still comparisons, then measure a contiguous short segment at native 24 fps before committing to the full test rendition. Record timings and flag any use of blended frames.

Reviewer question for the round: when the forward foot plants and the hand gesture begins, does the viewer's attention move to Arjuna's face and hand while the body still carries believable weight? Check normal-speed playback, a side-view footplant crop and a close-up for any sliding, unstable highlights or material shimmer.
