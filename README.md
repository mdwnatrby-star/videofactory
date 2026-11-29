# Video Factory
Makes 60-90 s vertical (720x1280) Arabic story and philosophy videos from a story script and a voice WAV. Command line only, no GPU, no accounts, no paid services.
Characters are the **Modern Stickman**: a line-body stickman with a head, eyes, fingers, clothes and shoes. Characters and places are generated from short specs (`docs/MODERN_STICKMAN.md`).

1. Setup (once): `./setup.sh`  (must end with `SELFCHECK PASS`)
2. Start here (humans and AI agents): `python3 vf.py org next --project work/<name>`  (prints the next missing step; `python3 vf.py org init --project work/<name>` makes a new project)
3. How the repo works and why: `docs/PHILOSOPHY.md` (Arabic and English). Owner's asks and their state: `docs/CHECKLIST.md`
4. How to write and film your first video: `docs/START_HERE.md`
5. Check everything: `python3 vf.py doctor` and `python3 -m unittest discover -s tests`

Status, honestly: the story renderer (`stickman3d`) works today. The Modern Stickman rig renders its own sample scene (`python3 modern_stickman/scene.py video out.mp4`) but is not yet wired into the story renderer or Arabic captions. Voices are a placeholder tone unless you supply real WAVs.

Folders: `core/` engine and the production chain, `styles/` renderers, `audio/` `qa/` sound and checks, `stories/` scripts and the cast, `modern_stickman/` the character rig, `docs/` guides (index in `docs/README.md`), `archive/` old looks and obsolete docs (kept, not deleted).
Needs Linux, Python 3.10+, Node 22+, ffmpeg, Chrome or Chromium. Repo rules for contributors: `AGENTS.md`.
