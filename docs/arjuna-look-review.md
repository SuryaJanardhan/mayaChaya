# Arjuna adult character look review

This is the look-approval milestone for the adult cast. The design uses human proportions, warm brown skin, tied dark hair, indigo shoulder cloth, bronze lamellae, layered cotton and madder sash fabric. The bow is displayed beside the character for review. The costume is an original cinematic interpretation.

The MakeHuman CC0 source mesh, default skeleton, vertex weights and two adult male morph targets are pinned in [the asset lock](../assets/arjuna-human.lock.json). Source files come from the MakeHuman repository's `makehuman/data/` directory at the pinned revision. The build verifies each checksum before loading. The editable body contains 13,380 weighted vertices on a 163-bone armature. Garment shells were fitted against the posed body with ray casts. Hair, clothes, armor, jewelry, bow, materials and studio lighting are original Blender geometry or procedural materials.

## Reproduce in Cloud

Stage the five filenames from the lock in `/workspace/mayachaya-human-source`. Run from the repository root:

```sh
blender -b -noaudio --factory-startup -t 2 --python-exit-code 1 \
  --python scripts/build_arjuna_look.py -- \
  --source /workspace/mayachaya-human-source \
  --output /workspace/mayachaya-arjuna-look/final
```

The builder writes a self-contained Blender file and four views at 560 × 740: front, three-quarter, profile, and face. The generated files remain in Cloud storage outside Git.

## Approval and next gate

Approve or request changes to the face and hair, adult proportions, costume palette, and overall silhouette. The body is weighted. Garments, facial details and the bow are separate editable objects without production deformation or hand attachment. After visual approval, check the rig's deformation and attachment poses before building the idle, walk, and focus/draw/recover clips. Karna and Krishna follow after this design and rig approach are established.
