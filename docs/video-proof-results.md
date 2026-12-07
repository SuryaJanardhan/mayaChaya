# Cloud video proof implementation

The implementation uses the installed Blender 4.3.2, Python 3.12 and FFmpeg/FFprobe 7.1.5. See the README for the command. The chosen test fixture uses Blender-generated original geometry, materials and transform joints for the traveler, plus procedurally synthesized PCM ambience and chime. The planned external rig import remains a separate integration test. No external models, sounds, installation or agent services were used.

The rendering process uses CPU Cycles, four samples and two light bounces. The first trial at 16 samples took 25.77 seconds for one 720 × 1280 frame. The four-sample starting frames took approximately 7–8 seconds each. Grain is visible at this setting. PNG frames are written atomically and checked for expected size and chunk integrity before reuse.

The Cloud command writes generated media outside the Git checkout. Publishing and analytics remain planned.
