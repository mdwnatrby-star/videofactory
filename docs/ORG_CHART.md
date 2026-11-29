# Production org chart (roles, gates, sign-off)

Source: the user's org chart (director signs every gate; pre-production, production, post/publish/analysis; verdict loops back to the next idea). Commands: `python3 vf.py org roles` (machine-readable map).

## Roles -> repo
| Role (chart) | Owner in repo | Artifact / contract |
|---|---|---|
| Director (المخرج) | `core/cinema/director.py` coverage; `core/org/gates.py` signs gates | `signoff.json` |
| Idea owner and researcher | `core/org/roles.py:idea` | `idea.json` (topic, audience, premise, claims with source or `invented`, risks, red_lines) |
| Screenwriter | `core/writers` | `script.json` (vf-script/1) |
| Character designer | `character_design` + `stories/cast/cast.json` | `artifacts/character_design.json` (palette, outfit, voice profile; warns on same colour, errors on same voice) |
| Pre-production voice lead | `vf.py write voices` | `artifacts/voice_lead.json`, one WAV per line |
| Storyboard artist | `storyboard` | `artifacts/storyboard.json` (a shot per line) |
| Planner / production manager | `core/showrunner.py` + gates | `round1.json`, gate reports |
| Rigger and animator | `styles/stickman3d` | frames |
| Camera and motion | `core/cinema/camera.py` | beat camera and cuts |
| Lighting lead | `core/cinema/set_dept.py`, `lighting` | `artifacts/lighting.json` (flat light, light jump warnings) |
| Sound lead | `audio/mix.py` | mix, loudness (QA) |
| Editor | `editor` | `artifacts/editor.json` (setups, average setup length) |
| Effects and colour | `effects_color` | `artifacts/effects_color.json` (palette and grade plan, plan only) |
| Sound and music | `music` | `artifacts/music.json` (cue sheet, no audio generated) |
| Publisher | STUB `publisher` | `artifacts/publisher.json`: manifest only, `executed:false`. Never logs in or uploads. |
| Analyst | STUB `analyst` | `verdict.json` written by a person; validated; `next_idea.json` is produced from it (the loop) |

## Project folder
`vf.py org init --project P --script S` creates `P/script.json` and `P/idea.json`. Render into the same folder: `vf.py produce --script P/script.json --out-dir P [--wavs ...]`.

## Gates
The lock gate fails while idea.json or script.json still hold template text.

Run `vf.py org gate --project P --gate lock|production|approval [--sign-by NAME --kind agent|human]`. Exit 0 = passed (and signed if asked), 2 = not passed.
1. **lock** (after pre-production): idea, script check, character design, voice profiles, storyboard all ok.
2. **production**: lock is signed and not stale; mp4 exists; automated QA passed; crew round has no blockers.
3. **approval** (after post): production signed; lighting, editor, colour, music artifacts ok; final video exists. Needs a `human` sign-off.

A sign-off stores who, kind, time and the hash of every file the gate covered. Changing a covered file makes it `stale`, and later gates refuse until the earlier gate is run and signed again. `--kind` is a declaration, not authentication: the agent must not sign `human` for the user. Only sign as human when the user said so in this conversation.

## Verdict loop
Write `P/verdict.json` {video, verdict keep|revise|retire, metrics (given by a person), lessons, next_idea {topic, why}}; `vf.py org run --project P --role analyst` validates it and writes `P/next_idea.json`, the start of the next project.

## Limits
Automated checks only: no taste, no listening, no playback. Publisher and analyst never touch accounts.
