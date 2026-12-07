# Arjuna — The Eye of the Bird

This one-minute Cloud film adapts the archery lesson from the Mahabharata's Adi Parva. In Ganguli's translation of Section CXXXV, Arjuna describes seeing the vulture's head and then releases. This short uses the bird's eye as the visual focus, adapts the dialogue and ends with the moment of concentration. [Ganguli translation](https://en.wikisource.org/wiki/The_Mahabharata/Book_1:_Adi_Parva/Section_CXXXV) Voices are conveyed through captions. The generated soundtrack uses original synthesized music and ambience.

## Production

- Start from the pinned, adult-proportioned MakeHuman-based Arjuna Blender file. See [the look build](arjuna-look-review.md).
- Stage one sandstone practice court, grove, adult hero and wooden bird. Shoot seven angles with progressively tighter framing and a final wide. The motion sequence keeps feet planted and follows a focus, raise, hold and settle curve. The bow follows the left hand. The hair, face accessories and eyes are attached to the rig for the moving shots.
- Blend rendered temporal samples from the 3D shots to 24 fps per cut and scale the portrait master to 720 × 1280. The source renders are 432 × 768 at 3, 4 or 8 fps depending on the shot. The highest source cadence is used for the raise. FFmpeg adds the title, embedded captions and soundtrack, then the runner probes and decodes the complete file.
- The independent reviewer checked seven Blender shots and required a visibly anchored sash and a clearer grip. The scene seats the top of the drape against the waist and the motion pass addresses the bow grip. For the finish, the reviewer compared the same corrected frame as raw (A), temporal-only de-noise (B), and combined spatial/temporal de-noise (C). C earned the finish slot at a reduced strength to preserve face and armor definition. Separate A/B/C scene and motion productions were not rendered. The [comparison rubric](one-minute-quality-pipeline.md) remains available for harder shots.

## Reproduce

From the Cloud repository, using installed Blender, Python and FFmpeg/FFprobe:

```sh
python3 scripts/build_arjuna_minute.py \
  --blend /workspace/mayachaya-arjuna-look/final/arjuna-look.blend \
  --output /workspace/mayachaya-minute
```

Use a clean output directory when changing source geometry, animation, lighting or cameras. Reusing the same folder allows interrupted renders to resume from existing shot frames. Generated media stays outside Git. Publishing and analytics are deferred.

## Verified Cloud delivery

- Seven cuts, 268 Blender source frames, 1,440 decoded H.264 output frames, 720 × 1280 at 24 fps, exactly 60.000 seconds of video and AAC audio. The full master decoded without errors. Measured audio was −18.8 LUFS integrated and −2.1 dBTP.
- Checked 480 armature poses at three-frame intervals. Maximum measured bow-center-to-palm drift and planted foot drift were below 1 mm. Independent review of a 45-frame excerpt and enlarged grip crops found no visible separation after the grip revision. Reviewed a representative encoded frame from every cut, including the embedded captions.
- Timings on this Cloud run were 1,333.15 seconds for scene render and first assembly and 104.83 seconds for the revised denoised master assembly. The source frames and final deliverables are under `/workspace/mayachaya-minute`. Final MP4 SHA-256 is `5471f7efa2329835581c28d45aa01088660a4ede952aefac672e973ea408d376`.
- Motion and costume are still blocking-level. The stylized set is deliberately simple, Arjuna's acting is restrained, and the dialogue is captioned. The sequence does not depict a complete archery draw.
