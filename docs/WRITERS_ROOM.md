# Writers' room (for agents)

Audience: AI agents. The repo does not write the story; you do. This unit refuses a bad script with exact reasons and turns a good one into the renderer's story format.

## Contract
- Input: `script.json`, format `vf-script/1`. Schema: `schemas/script.schema.json`. Example: `stories/scripts/firaq_bisabab_alab.script.json`.
- Check: `python3 vf.py write check --script S` -> JSON `{ok, errors, warnings, issues[{level, code, path, msg}]}`. Exit 1 on errors. `path` points at the exact field.
- Compile: `python3 vf.py write compile --script S --out story.json` (refuses when there are errors).
- Voices: `python3 vf.py write voices --script S` -> ordered rows `{n, file, scene, speaker, to, voice{gender, age, pace, style}, delivery{mood, intent, subtext}, text}`. One WAV per row, named `file`.
- Then run the loop: `docs/CREW_LOOP.md`.

## What you must write
- `characters.<id>`: `role`, `want`, `flaw`, `voice{gender, age, pace, style}`, optional `cast` (renderer look). The voice `style` is how this person talks; keep every line consistent with it.
- `scenes[]`: `id`, `place`, `world`, `light`, `role` (hook, setup, conflict, turn, resolution, closing), `purpose`, `conflict_or_change` (what changes), `characters`, `staging{id:{x, z?}}` (x 0 left to 1 right), `lines[]`.
- `lines[]`: `speaker` (must be in the scene), `to` (who is addressed), `text` (max 90 characters, one breath), `mood`, `intent`, `subtext` (what is meant, not said), `action` (what the audience sees), optional `pose`, `gaze`, `hl`, `present` (who is on screen this line), `others{id:{mood,pose}}` (reactions), `coverage` (hint to the director: master, ots, reaction, single, push, two_shot).
- `end_card`: the closing question or line shown on screen. `target_seconds`: default [45, 90].
- Structure rules enforced: first scene is the hook (first line 55 characters or less, warning), a turn scene and a resolution scene exist, every line has intent, subtext and action.

## Compile defaults (nothing is guessed)
Non-speakers default to pose stand, mood neutral, gaze toward. Voice pitch comes from voice gender and age. `structure` defaults to the first conflict, turn and resolution scene. Look defaults to flat. Everything else comes from the script.

## Limits
Rule based. It checks structure and form, not whether the story is good. Text quality, dialect and taste are decided by the writing agent and the user.
