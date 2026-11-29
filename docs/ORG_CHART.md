# Production org chart (roles, gates, sign-off)

![the owner's org chart](org_chart.jpg)

This image (`docs/org_chart.jpg`) is the core of the repo, supplied by the repo owner (relayed to the operating agent). In it: the pre-production voice lead (highlighted) feeds the planner; the release gate (بوابة الإجازة) sits between the sound and music lead and the publisher; the verdict paper returns to the next idea. The enforced chain follows it (`vf.py org next` ends with a MATCH line; `tests/test_org_chart.py`).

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

## Enforcement (mechanical, added)
`python3 vf.py org next --project P` lists the whole chain and the next missing step with the exact command. Chain order: idea, writers, character_design, **character_fidelity**, voice_lead, storyboard, planner -> LOCK gate -> animator, camera, lighting, sound -> PRODUCTION gate -> editor, effects_color, music -> APPROVAL gate (human) -> publisher -> analyst (verdict feeds the next idea).
- Every role writes `artifacts/<role>.json` with the hash of each upstream artifact (hand-off). Re-running an upstream role makes everything downstream `broken_handoff` until it is re-run in order.
- A step fails when missing, not ok, broken hand-off, made before the gate that must precede it (`out_of_order`) or changed after its own gate was signed.
- `vf.py produce` refuses a full render (exit 3, "BLOCKED") until the chain is complete up to the lock gate. `vf.py render` of your own story is refused unless it runs with `--project` on a complete chain; only tracked, unmodified shipped stories (CI demos) and `--frames` previews are exempt. The publisher role writes nothing until the approval gate is signed by a human.
- **Character fidelity**: `stories/cast/default_cast.json` locks the default cast (hakim, layla) by hash. Other characters, inline `cast` overrides of a default character, or edits to the default entries in `cast.json` fail the check unless `<project>/cast_override.json` carries the user's own words (`approved_by_user`, `user_quote`, `characters`). Run `python3 qa/fidelity_sheet.py --project P --reference <user sheet>` (side by side with the user's sheet; the image is gitignored, the sheet is never stored), look at it, then `vf.py org review --project P --by NAME --accept ids --sheet-sha <printed hashes>`. The review is bound to the exact cast and image; change a character and it goes stale. Set a new default only with `vf.py org cast --ids ... --quote "<the user's words>"`.
- **Cannot guarantee**: that anyone really looked, that the characters look right, or that the video is good. `--kind` and `signoff.json` are declared, not authenticated; an agent that edits the checker itself can defeat it (git history shows that).
- **Matches the owner's org chart image** (checked by `tests/test_org_chart.py`; `vf.py org next` prints the Arabic label of each step and ends with a one-line `MATCH` proof). Same roles in the same order, three gates (lock, production, approval), the director signs every gate, the verdict returns to the next idea (`vf.py org init --project NEW --from-project OLD` starts from the analyst's `next_idea.json`). One extra sub-check is kept inside the character designer: `character_fidelity`, shown in Arabic as "فحص الهوية والنمط (ضمن مصمم الشخصيات)". For Modern Stickman projects it runs the style gate.

