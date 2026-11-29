# AGENTS.md: rules for any agent or developer working on this repo

Video Factory makes 60 to 90 s vertical narrated videos (target: TikTok, Reels, Shorts) from a story JSON plus a voice file. The primary style is `stickman3d`: a rigged 3D stickman acting in 3D sets with a camera rig (see `docs/STICKMAN3D.md`). The 2D `stick` style is legacy/fallback. This file is the entry point. Keep it short and true.

## Start here (enforced)
Run `python3 vf.py org next --project <your project folder>` before anything else. It prints the production chain and the next missing step. `produce` and full renders refuse to run past a gate whose steps are missing. Default cast: hakim and layla (`stories/cast/default_cast.json`).

## Read first (10 minutes)
0. `docs/START_HERE.md` (cold start: setup, first video, story and dialogue quality bar)
1. `README.md` (what it is, how to run)
2. `docs/ROADMAP.md` (status per style, what is next, known gaps) and `CHANGELOG.md`
3. `docs/STICKMAN3D.md`, `archive/docs/STICK_FORMAT.md` and `docs/VISUAL_DIRECTION.md` (story format and directing rules)
4. `docs/EMOTIONAL_STORY_GUIDE.md` (for painful-story-with-hope videos)
5. `docs/AGENT_GUIDE.md` (runbook for producing a video)

## Crew (read before changing story, shots or timing)
`python3 vf.py crew` prints the units. Writers' room: `docs/WRITERS_ROOM.md`. Crew loop and notes: `docs/CREW_LOOP.md`. Cinema crew: `docs/CINEMA.md`.

## Where things live
- `vf.py` CLI: doctor, validate, lint, visual-audit, draft, render
- `core/` validate, lint, visual_audit, autostage, engine, common JS. `styles/<name>/` one renderer per style (stickman3d has lib3d, rig, props, worlds, style)
- `audio/` voice analysis, loudness, mix. `qa/` automated checks. `schemas/` story schema. `stories/` examples. `tests/` unit tests

## Workflow rules
- Work on `main`. Small commits with clear messages. If you use a branch or PR, keep it short-lived (hours to a day) and merge it promptly with a normal merge; delete the branch after merging. No long-lived branches: context gets lost.
- Before every push, all must pass:
  - `python3 vf.py doctor`
  - `python3 -m unittest discover -s tests`
  - `python3 vf.py validate --story STORY --style stick` and `python3 vf.py lint ...` on the stories you touched
  - `node --check` on every JS file you changed (`for f in styles/stickman3d/*.js; do node --check $f; done`), and render a few frames and look at them
- Change behaviour, then update docs in the same commit. Add a line to `CHANGELOG.md`. Update `docs/ROADMAP.md` when a gap is closed or found.
- Add a unit test when you add a validation rule, lint rule or audit.
- Never commit secrets, tokens, passwords, API keys, or render outputs (`*.mp4`, `*.wav`, `build/`, `work/`). Never put model, vendor or API names in story files or docs that ship with videos.
- Do not change repository settings, collaborators or visibility. Those belong to the owner.

## Honesty rules (important)
- Automated checks (QA numbers, lint, audit) are not the same as watching and listening. Say which one you did. Never claim a video "looks good" or "sounds good" unless a person did that or you inspected the actual frames; say what you saw.
- The tools cannot judge emotional truth or virality. Do not claim they can.
- Stories are fiction unless the owner supplies a real one; label fiction clearly. No graphic content, no exploiting real tragedies.

## How to produce a proof render
```
./run.sh stories/emotional/khubz_ummi_3d.json stickman3d --placeholder
# or a real voice: ./run.sh STORY.json stick voice.wav     (PLATFORM=tiktok for the 1080x1920 preset)
```
- On a 2-core machine use `--jobs 2`; more jobs can exhaust memory and hang.
- Outputs go to `build/<name>_stickman3d/`: mp4, `_qa.json`, `_contact.png`. Look at the contact sheet and several full frames before reporting. A placeholder tone voice means the result is a visual proof only.

## Handoff note template (put it in your PR or final message)
What changed, what you ran (commands and results), what you looked at (frames, audio or neither), what is still broken, what is next.
