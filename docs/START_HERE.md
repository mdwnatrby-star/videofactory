# START HERE (cold-start brief for AI agents)

**If the user said "install this repo and show me a sample of your work": the sample must be YOUR OWN original video, not anything that ships in this repo.** The example script, the template, `docs/WORKED_EXAMPLE.md` and the `build/selfcheck` render are reference material for learning the format. Never render, rename or deliver them as your work. Do this: (1) `./setup.sh`, (2) read sections 4 and 3 below, (3) invent your own idea, (4) go through the org flow in section 3 (idea, script, characters, voices, storyboard, lock gate, render, production gate), (5) deliver your own mp4 and contact sheet plus an honest limits note (what you inspected, that you could not hear or watch it unless you did, that voices are a placeholder tone unless you recorded real ones). The user cannot edit this repo for you and may judge only by what you deliver, so the quality of your idea, heroes and dialogue is the sample. If the user's taste is unclear (language or dialect, length, themes to avoid), ask numbered questions; do not guess.

You are an AI agent with a terminal. This repo makes 60-90 s vertical Arabic story and philosophy videos with Modern Stickman heroes (flat 2D, drawn by code). Every story gets NEW characters and NEW places that you choose. Your job is to write a good story first and film it second. Most bad results come from skipping the writing. Follow these steps in order. Do not use the legacy `stick` style, `cast_ref` characters (hakim, layla, murad, nour: the old ink look) or the demo pair samir and lina unless the user asks. The lock gate rejects them.

## 1. Setup (one command, about 1 minute)
```
./setup.sh
```
It installs numpy and scipy, checks node, ffmpeg and Chrome, runs the unit tests, checks the example script and renders 6 test frames. It must end with `SELFCHECK PASS`. If a step says FAIL, fix only that step (missing Chrome: set `CHROME_BIN=/path/to/chrome`; Python 3.10+, Node 22+, ffmpeg with libx264 are required) and rerun `python3 vf.py selfcheck`. No account, token or secret is needed for any step here.

## 2. See the format (reference only, do NOT deliver; old look, format only; 3 commands)
```
python3 vf.py crew                                  # who owns what, in pipeline order
cat stories/scripts/firaq_bisabab_alab.script.json  # a finished screenplay: copy its shape
python3 vf.py produce --script stories/scripts/firaq_bisabab_alab.script.json --out-dir build/reference_example
```
The last command writes `build/reference_example/render/firaq_bisabab_alab_stickman3d.mp4` (placeholder tone instead of speech), a QA json and a contact sheet. Look at the contact sheet before you write anything of your own.

## 3. Write your own video (the org flow)
1. `python3 vf.py org init --project work/<name>` creates `work/<name>/idea.json` and `script.json` from the Modern Stickman templates. Rewrite BOTH completely: the lock gate rejects template text, template character ids and copies of the shipped example.
2. `idea.json` (researcher): topic, audience, premise, claims with a source (or `invented: true` for fiction), risks, red lines. Ask the user for red lines if unknown.
3. **Cast step (required).** `script.json` keeps `"style": "modern_stickman"`. For THIS story decide who the people are (age, job, clothes, build) and where each scene happens. Rename the `CHANGE_ME_*` ids to your own. Per character, either `"ms": "<id>"` from `stories/cast/modern_stickman_cast.json` (abu_salem, noor, omar, sara), or `"cast": {short spec}` you write (hair, headwear, beard, build, colours: `docs/MODERN_STICKMAN.md`), or leave both out and the look is generated from the id. See what you made: `python3 modern_stickman/cast_sheet.py build/cast.png`. Per scene set `"ms_place"` (room cafe office market street park rooftop desert, plus time and weather). Do NOT use `cast_ref`, and do not use samir and lina (the gate errors if they are the whole cast and you give no `reuse_cast_reason`). A different story gets different people and places. Give each a different voice `style`. Then `script.json` rules are in `docs/WRITERS_ROOM.md`. Check: `python3 vf.py write check --script work/<name>/script.json`. Fix every error, read every warning.
4. Lock gate: `python3 vf.py org gate --project work/<name> --gate lock --sign-by <your name> --kind agent`. It runs the character designer, voice lead and storyboard roles and writes `artifacts/*.json`. Read them, fix, repeat.
5. Draft: `python3 vf.py produce --script work/<name>/script.json --out-dir work/<name>`. Look at the contact sheet and the crew notes (`docs/CREW_LOOP.md`). Revise the script, repeat 3 to 5 until there are no errors or blockers.
6. Voices: `python3 vf.py write voices --script work/<name>/script.json` lists one row per line (speaker, voice profile, delivery, text, file name). Record real voices if you have a voice tool or the user supplies them, then `python3 vf.py produce --script ... --out-dir work/<name> --wavs 01.wav 02.wav ...` in line order. Otherwise the video has a placeholder tone: say so.
7. Production gate: `python3 vf.py org gate --project work/<name> --gate production --sign-by <your name>`. For the final cut also run `org run --role lighting|editor|effects_color|music`. The approval gate needs the user's own sign-off: never sign it as human yourself.
8. Deliver `work/<name>/render/*.mp4` and the `*_contact.png`, with the limits note.

### Voice hook (you make the voice, the repo does not)
The script holds the Arabic lines. Make one WAV per line on your own machine and save it as `<project>/voice/NN.wav`, NN = the line number in the whole script (`python3 modern_stickman/story.py --project P --out x.mp4 --list` prints numbers, FOUND or placeholder). The renderer syncs captions and mouth to each WAV. A missing WAV gets a placeholder tone, so the pipeline always runs, but the tone is not speech: never deliver a final video with placeholders.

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

Characters and places: you (the installing agent) choose or generate them. The owner approved the Modern Stickman style once, and that covers every character and place you build inside it. See `MODERN_STICKMAN.md`.
