# Animated archer moment proof

This is a motion proof using the Quaternius Ranger as a licensed stand-in, not the approved Arjuna character. Its purpose is to test an actual full-body action: run into the courtyard, plant, draw, release, and strike a target. The camera tracks the run and holds the archer and target in one 9:16 frame. It does not rely on a still image or a close-up zoom.

The creator's [RPG Character Pack](https://quaternius.com/packs/rpgcharacters.html) is CC0 and includes textured, rigged, animated fantasy characters. The self-contained glTF used here came from a public conversion mirror; see [the asset lock](../assets/ranger-source.lock.json) for its exact URL, SHA-256 and provenance limit. No asset or Blender file is committed. Before production use, compare the conversion with an official creator download and inspect geometry, rig, materials and rights again.

## Reproduce locally

Download the locked glTF to `cloud/third-party/quaternius-ranger/Ranger.gltf` and check its SHA-256. Run with Blender 4.3.2:

```sh
blender -b -t 2 --python-exit-code 1 --python scripts/build_ranger_moment.py -- \
  --asset cloud/third-party/quaternius-ranger/Ranger.gltf \
  --output cloud/ranger-moment
```

The script renders frames 1–120 at 24 fps and 360 × 640. It also saves an editable `ranger-moment.blend`. Pass `--frame 80` to render only a review still. Encode the final MP4 with `bash scripts/encode_ranger_moment.sh cloud/ranger-moment previews/ranger-moment.mp4`. The encoder adds original synthesized ambience and an impact cue at frame 90.

## Observed local result

Blender 4.3.2 rendered all 120 frames with EEVEE. FFprobe measured a 5.000-second MP4 with 360 × 640 H.264 video at 24 fps and AAC audio. Review frames 24, 48, 80 and 90 show the Ranger crossing the frame, planting, drawing and a visible arrow impact. The [review clip](../previews/ranger-moment.mp4) is a staging and animation proof. The character and court remain visibly game-stylized, the arrow is a simple projectile, and foot contact, cloth behavior and the sound mix still need closer review. This is not the quality target for a finished Mahabharata short.

## Review gate

Inspect the full MP4 at normal speed. Check whether the run has visible translation and foot contact, whether the draw and release are readable at phone size, whether the arrow reaches the target, and whether the impact sound aligns with the target flash. The asset is stylized game art; it is an animation and staging proof, not the painterly adult Arjuna finish. Do not use it to claim the Mahabharata character design is solved.
