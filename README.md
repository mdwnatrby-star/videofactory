# Video Factory

![Org chart: the core of this repo](docs/org_chart.jpg)

**كل مشروع في هذا المستودع يتبع هذا المخطط، بهذا الترتيب، والمخرج يوقّع على كل بوابة.**
**Every project in this repo follows this chart, in this order, and the director signs every gate.**

Makes 60-90 s vertical (720x1280) Arabic story and philosophy videos from a story script and a voice WAV. Command line only, no GPU, no accounts, no paid services.
Characters are the **Modern Stickman**: a line-body stickman with a head, eyes, fingers, clothes and shoes. Characters and places are generated from short specs (`docs/MODERN_STICKMAN.md`).

1. Setup (once): `./setup.sh`  (must end with `SELFCHECK PASS`)
2. Start here (humans and AI agents): `python3 vf.py org next --project work/<name>`  (prints the next missing step; `python3 vf.py org init --project work/<name>` makes a new project)
3. How the repo works and why: `docs/PHILOSOPHY.md` (Arabic and English). Owner's asks and their state: `docs/CHECKLIST.md`
4. How to write and film your first video: `docs/START_HERE.md`
5. Check everything: `python3 vf.py doctor` and `python3 -m unittest discover -s tests`

Every story gets new characters and places chosen by the agent (see `docs/START_HERE.md`, step 3). Status, honestly: the story renderer (`stickman3d`) works today. The Modern Stickman rig now renders a whole story with Arabic karaoke captions (`python3 modern_stickman/story.py --project P --out out.mp4`). `vf.py produce` uses it for projects with `"style": "modern_stickman"`, inside the org gates. A full 77 s test story was rendered with a placeholder tone (not speech). Voices are a placeholder tone unless you supply real WAVs.

Folders: `core/` engine and the production chain, `styles/` renderers, `audio/` `qa/` sound and checks, `stories/` scripts and the cast, `modern_stickman/` the character rig, `docs/` guides (index in `docs/README.md`), `archive/` old looks and obsolete docs (kept, not deleted).
Needs Linux, Python 3.10+, Node 22+, ffmpeg, Chrome or Chromium. Repo rules for contributors: `AGENTS.md`.
