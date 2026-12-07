# Indian royal and Mahabharata character sourcing

The target is an adult human character with convincing full-body 3D movement. Reviewed public listings, visual thumbnails, author descriptions, license labels, face and animation counts. Rig deformation, file contents and uploader provenance still require review once an authorized download is available. Sketchfab's official download API returned 401 for the lead, dhoti character and crown. No third-party character mesh was imported.

| Candidate | Observed | Decision |
| --- | --- | --- |
| [Ancient Indian Warrior by RustyGREINDER](https://sketchfab.com/3d-models/ancient-indian-warrior-dba79e75dd7e4c32aa9867bd231f7914) | Listing is CC BY 4.0, about 40.7k faces, one animation. Adult body, gold/dark upper armor and draped lower outfit. Creator describes it as game-ready and asks users to notify them. | Best ready-to-test lead for adult warrior body and costume. Use official download, record attribution and address the creator's request before adoption. Inspect joint coverage, face, material maps and garment deformation. |
| [Indian Man In Dhoti by anandmohan662](https://sketchfab.com/3d-models/indian-man-in-dhoti-54b9e050d0d6424b848a04bec02a85d0) | CC BY 4.0, about 21.6k faces. Creator describes a rigged game model and the listing shows zero clips. Preview shows a modern blue top. | Backup for rigged body and garment construction. Needs a substantial costume change for a royal character. |
| [Indian Crown (Updated) by artoondesigns18](https://sketchfab.com/3d-models/indian-crown-updated-7ac88773a799434091fabdd920aa7ef3) and [Dhoti 01 by mayurmistry7293](https://sketchfab.com/3d-models/dhoti-01-28c6552f266841e481431f168ed2f7d0) | Both CC BY 4.0. Crown about 32.7k faces, dhoti about 61.6k. Both static. | Reusable wardrobe candidates. Fit and weight the dhoti and simplify the crown if needed. Use the crown selectively for a king or formal court look. |
| [Bhishma by Encient Indian Maharaj](https://sketchfab.com/3d-models/bhisma-character-from-mahabharat-3a0fd6785c504a8ab5ea9aaee3cab454) | CC BY 4.0, about 143k faces and no listed clips. Character concept presented with arms out. | Strong Mahabharata visual reference. Rig and material readiness need verification. |
| [Warrior Karna by harisundar504](https://sketchfab.com/3d-models/warrior-karna-48f648362f9943a289bc2c9478981a96) and [Arjuna — Nusantara by medy_782](https://sketchfab.com/3d-models/arjuna-nusantara-b2e746f212984a6c9734a3894aa422a9) | CC BY 4.0, about 465k and 1.50M faces, both with zero listed clips. Arjuna uses Javanese wayang-inspired styling. | References for silhouette and shape language. They would require material, topology, rig and regional-style review to meet the current brief. |

CC BY attribution should include asset name, creator, source link, license and changes made. A listing license does not establish rights to any embedded third-party assets.

## Ready on Cloud

Retrieved Mesh2Motion's formal walk, subtle idle, bow draw and a held pose from its CC0 human animation library. Blender 4.3.2 could not import the upstream meshopt-compressed GLBs directly. Converted the embedded compression with pinned meshoptimizer 0.24.0 and opened all four in Blender. Each imported on a 66-bone armature. Blender sampled different poses in the walk, idle and draw. The hold is a static pose.

The verified files, license and report are available as the [Blender-ready motion pack](../assets/motion/royal-motion-blender.tar.gz) in this checkout. [The asset lock](../assets/royal-motion-source.lock.json) records original and converted checksums. [Upstream asset license](https://github.com/Mesh2Motion/mesh2motion-app/blob/342da14956893dab0d2a4687588c2ce09f423e01/LICENSE-CC0.MD).

For conversion, retrieve the [meshoptimizer 0.24.0 archive](https://registry.npmjs.org/meshoptimizer/-/meshoptimizer-0.24.0.tgz), extract `package/meshopt_decoder.module.js` as `meshopt_decoder.mjs`, and run `node scripts/decompress_motion_glb.mjs meshopt_decoder.mjs input.glb output.glb`. The converter checks the decoder hash. These clips have not been retargeted to the existing 163-bone adult Arjuna puppet.

## Reference comparison

On receipt of the user video, assess the adult face and silhouette, wardrobe materials, lighting, shot scale, camera motion, acting and animation cadence. Run a short common test with the imported warrior if available and the current MakeHuman base as a control. Test the formal walk, weight shift and one deliberate hand gesture in full 3D. Review planted feet, fingers, cloth clearance, eye direction and playback at normal speed. For performance references, use the user footage for style analysis and clear motion footage for pose reference or capture before retargeting.
