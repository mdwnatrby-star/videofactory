# START HERE (cold-start brief for AI agents)

You are an AI agent with a terminal. This repo makes 60-90 s vertical Arabic story and philosophy videos with 3D stickman heroes. Your job is to write a good story first and film it second. Most bad results come from skipping the writing. Follow these steps in order. Do not use the legacy `stick` style or old story files unless the user asks.

## 1. Setup (one command, about 1 minute)
```
./setup.sh
```
It installs numpy and scipy, checks node, ffmpeg and Chrome, runs the unit tests, checks the example script and renders 6 test frames. It must end with `SELFCHECK PASS`. If a step says FAIL, fix only that step (missing Chrome: set `CHROME_BIN=/path/to/chrome`; Python 3.10+, Node 22+, ffmpeg with libx264 are required) and rerun `python3 vf.py selfcheck`. No account, token or secret is needed for any step here.

## 2. See what good looks like (3 commands)
```
python3 vf.py crew                                  # who owns what, in pipeline order
cat stories/scripts/firaq_bisabab_alab.script.json  # a finished screenplay: copy its shape
python3 vf.py produce --script stories/scripts/firaq_bisabab_alab.script.json --out-dir build/example
```
The last command writes `build/example/render/firaq_bisabab_alab_stickman3d.mp4` (placeholder tone instead of speech), a QA json and a contact sheet. Look at the contact sheet before you write anything of your own.

## 3. Write your own video
1. Copy `stories/scripts/template.script.json` to `stories/scripts/<name>.script.json`. Fill every field. Rules for each field are in `docs/WRITERS_ROOM.md`.
2. Pick heroes from `stories/cast/cast.json` with `"cast_ref": "<id>"` (murad, zein, hakim, nour, ...). Give each hero a different voice `style`.
3. Check: `python3 vf.py write check --script stories/scripts/<name>.script.json`. Fix every error (the path names the field). Read every warning.
4. Produce a draft: `python3 vf.py produce --script ... --out-dir build/<name>`.
5. Look at the contact sheet and the notes the crew printed (`docs/CREW_LOOP.md`). Fix the script, repeat step 3 and 4. Stop when there are no errors, no blockers, and the contact sheet reads as a story.
6. Voices: `python3 vf.py write voices --script ...` lists one row per line (speaker, voice profile, delivery, text, file name `NN.wav`). Record them with a voice tool or the user. Then `python3 vf.py produce --script ... --out-dir build/<name> --wavs 01.wav 02.wav ...` (in line order). Without real voices say so: the result is a placeholder tone.
7. Deliver the mp4 plus the contact sheet. Say what you inspected and what you could not (you cannot hear audio or watch motion unless you did).

## 4. The quality bar (read before you write)
**Story.** One idea, one change. In 60-90 s: a hook in the first line (a loss, a question, a contradiction), a person who wants something, something in the way, a turn, a payoff, then one line the viewer carries away. Stakes must be personal and concrete (a father, a job, a debt, a goodbye), not an abstract lecture. The ending gives hope or a question, never a moral sermon. Cut every line that does not change what the viewer feels or knows.

**Heroes.** Two or three people, no more. Each one wants something and has a flaw (the script requires `want` and `flaw`). A hero must be recognisable in silhouette and colour (use the cast library). The same hero keeps the same look and the same voice in every video. Give the antagonist a reason the viewer understands.

**Voice.** Each character speaks differently: rhythm, register, how much they say. Elder: short formal sentences. Young woman: soft, hesitates at painful words. Write the `voice.style` first, then write lines that match it. Pick a language register once (standard Arabic or one dialect) and keep it in every line; ask the user which if it is not stated.

**Dialogue that sounds spoken.** Read each line aloud in your head in one breath. 4 to 14 words, 90 characters at most. Short sentences. Real speech interrupts, hesitates and answers: let the second person answer the first, do not make everyone narrate. Say less than you mean (subtext). No lecture words, no stacked adjectives, no explaining feelings that the face already shows. Do not start three lines with the same word. A bad line explains ("I feel very sad because my father refused"). A good line shows ("He did not even look at me.").

**Pictures do half the work.** For every line write what the audience sees (`action`) and what is meant (`subtext`). If the picture only repeats the words, change the picture.

**Never do:** invent facts about real people, use real people's likeness, put sermons in a villain's mouth, change the user's recorded words without asking, publish anything.

## 5. Honest reporting
You can check structure, timing, loudness and frames. You cannot judge taste, hear the voices or feel the pacing unless you really did. Say which. If something is unclear, ask the user a numbered question; do not guess.

## Org chart and gates (optional for a quick draft, required for a final cut)
`python3 vf.py org init --project P --script S`, then `vf.py org gate --project P --gate lock --sign-by <you>`. Three gates (lock, production, approval) record the director's sign-off. The approval gate needs the user, not you. See `docs/ORG_CHART.md`.

## Map
`docs/ORG_CHART.md` roles and gates. `docs/WRITERS_ROOM.md` writing contract. `docs/CREW_LOOP.md` crew and notes. `docs/CINEMA.md` set, continuity, director, camera. `docs/LOOK.md` the flat 2D-stickman look. `docs/WORKED_EXAMPLE.md` one full run. `docs/STICKMAN3D.md` renderer details. `AGENTS.md` repo rules (branches, checks before a push).

Legacy material (old stick-style demos, briefs, runbooks) was moved, not deleted, to `archive/`. Ignore it unless the user asks for a legacy style.
