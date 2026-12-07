# Cloud video proof implementation

The implementation uses the installed Blender 4.3.2, Python 3.12 and FFmpeg/FFprobe 7.1.5. See the README for the command. The chosen test fixture uses Blender-generated original geometry, materials and transform joints for the traveler, plus procedurally synthesized PCM ambience and chime. The planned external rig import remains a separate integration test. No external models, sounds, installation or agent services were used.

The rendering process uses CPU Cycles, four samples and two light bounces. The first trial at 16 samples took 25.77 seconds for one 720 × 1280 frame. The four-sample starting frames took approximately 7–8 seconds each. Grain is visible at this setting. PNG frames are written atomically and checked for expected size and chunk integrity before reuse.

The Cloud command writes generated media outside the Git checkout. Publishing and analytics remain planned.

## Arjuna-inspired iteration

The creative direction is the Mahabharata. The shot is a stylized homage to Arjuna's focus on the bird's eye during Drona's archery test. The glowing eye, staging and costume are creative additions. The video depicts the aim and focus beat.

The hooded KayKit variant was reviewed at five frames and dropped after the creative brief specified recognizable Mahabharata heroes. The Arjuna iteration uses the open-faced KayKit Rogue as a skeletal and mesh base. It has an embedded texture, 41 bones, idle and aiming clips. The [asset lock](../assets/arjuna-base.lock.json) pins the upstream source and digest. Kay Lousberg's [license text](https://raw.githubusercontent.com/KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0/672074b73ba276876a19e8816ecdc5241817ab47/LICENSE.txt) explicitly specifies CC0 for commercial and other uses.

Original changes include a warm wardrobe palette, a gold diadem and armlets, a hand-mounted bow, a wooden bird on a training perch and inscribed stonework. The Blender render uses a lower camera angle, warmer key and restrained glow on the target. FFmpeg uses light spatial/temporal denoising and a short Arjuna title treatment. We reviewed five low-resolution pose frames, revised the wardrobe and silhouette, then reviewed the updated opening, focus and end poses before the full render.

## Verified Arjuna output

- FFprobe and full decode verified H.264 at 720 × 1280, 24 fps, 120 distinct decoded frames, five seconds, plus 48 kHz AAC audio.
- The full render and verification took 864.70 seconds in Cloud. Removing frame 60 caused the next run to regenerate only that frame. The other 119 cached frames kept their checksums and modification times. The replacement frame was visually valid and did not match its original PNG byte-for-byte.
- The bird-eye region increased by 8.09 luma levels at frame 60. Decoded audio RMS rose from 1174.41 to 10067.31 in the windows immediately around the same cue. Peak decoded amplitude was 17461 of 32767.
- Reviewed the full 120-frame contact sheet and the opening, aiming and ending poses. The character is still a stylized low-poly study. A custom Mahabharata cast with authored faces, silhouettes and costumes is the next visual-quality milestone.
- Manifest, corrupted-PNG and wrong-asset checks rejected the invalid inputs. The assembled MP4 and verification JSON are in the authorized Cloud output directory at `/workspace/mayachaya-video-arjuna`.
