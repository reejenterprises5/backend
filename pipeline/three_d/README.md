# 3D look (Blender) - reference code

`ep17_example/` is the unchanged Episode 17 code, kept so a later 3D episode does not start from zero:
- `scene3d.py`: asset library (kid, camera, Moon ground, star, phone, capsule, lights)
- `anim3d.py`: the 8 Ep17 shots, 2D text layer and the resumable renderer

Not a general tool yet: `anim3d.py` works on the folder it sits in, so copy both files into the new
episode folder and rewrite the shots. Needs Blender `bpy` 5.3.1 in `~/.cache/blender-venv` (not installed
by `setup_env.sh`). Settings used: Cycles CPU, 720x1280, 16 samples + denoise, about 7 s per picture,
under 2 h for 52 s. Assemble with `assemble.py --light-subs` if the owner wants white subtitles.
The usual Shorts look stays the default; use 3D only when the owner asks. See `channel/lessons.md`.
