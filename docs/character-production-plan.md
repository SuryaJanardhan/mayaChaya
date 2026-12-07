# Adult Mahabharata character and motion plan

The visual target is mature, grounded cinematic realism. Use adult human proportions, distinctive facial structures, convincing anatomy, layered fabrics and culturally researched costume. The earlier KayKit render demonstrated the pipeline and its chibi designs were rejected for the cast. Future review starts with one static Arjuna asset. Get approval on the look before producing motion or extending the cast.

## Asset decision

| Source | Evaluation and decision |
| --- | --- |
| [MakeHuman](https://github.com/makehumancommunity/makehuman) | Recommended adult human base. The official repository exposes the human OBJ, default skeleton definition and vertex weights. Together they are about 2.8 MB. The [official license](https://github.com/makehumancommunity/makehuman/blob/master/LICENSE.md) distinguishes CC0 graphical assets from AGPL program code. Verify a concrete revision, the compatible topology and deformation before adopting it. Inspect skin, hair and costume licenses individually. |
| [Blender Studio](https://studio.blender.org/characters/) | Reference candidate for production rig controls and deformation quality. Cloud received HTTP 403 from the Rain and Snow character pages. The files, sizes and terms remain unverified. |
| [Mesh2Motion](https://mesh2motion.org/) | Its site identifies the motion library as CC0. Candidate for idle and walk, after inspecting the selected clips and verifying scale, joint orientation, hip movement and foot planting on the adult rig. |
| [Mixamo](https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html) | Adobe describes royalty-free commercial project use. Optional for motion if an authorized account is available and the terms cover the exact use and distribution. |
| Rotoscope reference | Use owned or explicitly licensed motion footage as pose reference. In Blender, place key poses from the reference, then animate the root, hips, elbows, head and hands with the character's proportions in mind. Record the source and allowed uses. Use hand-keyed motion where footage is unavailable. |

## Review and build order

1. **Approve one adult character look.** Stage a verified MakeHuman asset and render Arjuna in neutral studio light. Show a full-body front and three-quarter view, a profile and a face close-up. Review adult proportions, expression, hair, cloth and armor. Use a muted indigo and bronze palette, a clear archer silhouette and period-inspired textile layering. Reference ancient Indian dress and iconography without claiming the design reconstructs an exact historical costume.
2. **Prove deformation on that rig.** Check shoulder lift, elbow and knee bends, neck rotation, wrist orientation, cloth intersections and prop attachment. Show neutral and action poses at matching camera angles. Keep source meshes, garment meshes, bones and rig controls editable in an individual Blender file.
3. **Author and review motion.** Start with two reusable clips, a grounded idle and an in-place walk. Retarget and fix root movement and planted feet. Then key Arjuna's focus, rise to aim, hold and recovery from pose references. Verify hand and bow contact, gaze and arcs from front and side. Use short motion previews for asset review.
4. **Extend the cast after Arjuna is approved.** Keep the rig conventions and create new faces, body silhouettes and costumes. Give Karna a broader profile, solar motifs, and a controlled brace and reset. Give Krishna an adult silhouette, peacock and flute motifs, and a calm counsel gesture with restrained hand and head motion. Review each static design before producing its motion.
5. **Package and verify.** Save one packed `.blend` per character with named, reusable Actions and asset-marked collections. Track asset source revision, license, checksum, rig compatibility and clip source. Reopen each file in a clean Blender session, verify textures and Actions, and inspect reference poses and motion previews. Commit build sources and verification in Cloud. Episode rendering stays deferred during asset development.

The next approval is the Arjuna visual direction. No paid service, hosted account, system install or large download is part of this proposal.
