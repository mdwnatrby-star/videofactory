# Operating guide for muse.ai (agent-facing)

Goal: turn a plain-text brief into a finished vertical video with this factory. You write a story JSON, supply a voice WAV, run one command, check the QA result, and deliver the MP4.

## 0. Inputs
- A brief (plain text). Example: archive/stories/example_brief.txt.
- A voice recording or synthesized speech WAV of the phrases, in order, with a short pause between sentences. You must produce this; the factory has no voice. For a dry run use `--placeholder-voice` (tones, not speech).
- Visual language: `stick`, `documentary`, `infographic`, `news`, or `spatial3d`. Choose with explicit `director.content_mode` and `--style auto`, or specify `--style` manually. Do not force Stick/story structure onto data, product, abstract or spatial concepts. See archive/docs/DIRECTOR_AND_SPATIAL3D.md.

## 1. One-time setup (on the machine that runs it)
```
pip install -r requirements.txt
python3 vf.py doctor
```
Doctor must print all checks OK (ffmpeg, a Chromium browser, fonts, python packages). If it fails, fix what it names and re-run. Do not render until it passes.

## 2. Brief to story JSON
1. Split the script into short sentences (at most 90 characters each; 2 to 4 seconds spoken). Aim for 8 to 40 phrases. Natural speech, no emoji.
2. Write `stories/<name>.json` following schemas/story.schema.json. Start from archive/stories/demo_stick_reply.json.
3. For `stick`: define `cast`, then one `beats` entry per phrase (same length as `phrases`). Read `docs/VISUAL_DIRECTION.md`; the image action must add meaning beyond the spoken line. A beat may intentionally hold the previous image.
4. Make the voice WAV by reading `phrases` in order.
5. Validate:
```
python3 vf.py validate --story stories/<name>.json --style stick
```
Exit code 0 and "OK" means the structure is valid. Otherwise it prints one error per line; fix each and re-run. Common: beats length differs from phrases, unknown pose or prop, `hl` not a substring of the phrase.

## 2b. Independent visual direction

Read `docs/VISUAL_DIRECTION.md` before authoring Stick beats. Set `visual_director: true`; write `visual.intent`, `visual.subtext`, and `visual.action` for each authored beat. Add composition and camera notes where useful. These are production directions, not rendered captions.

Use attached props for objects actually held by a character. Use gaze, pose, spacing, and camera focus to express relationships. Stillness is allowed when purposeful. Use `visual.hide_subtitle: true` only for a deliberate image-only beat.

Run `python3 vf.py visual-audit --story stories/<name>.json`. It checks direction completeness and references only; it cannot judge whether the rendered image communicates the intended meaning. Then lint, validate, and perform the mute / image-only / full-playback reviews described in the guide.

## 3. Render
```
python3 vf.py render --story stories/<name>.json --style stick --voice voice.wav --out build/<name>
```
Outputs in the out dir: `<name>_<style>.mp4`, `<name>_<style>_contact.png` (frame sheet), `<name>_<style>_qa.json`.
Long jobs: if the command times out (each call under about 110 s on slow machines), run the same command again with `--resume`; it renders only missing frames.
Shortcut: `./archive/run.sh stories/<name>.json stick voice.wav`.

## 3b. Short-video (TikTok, Reels, Shorts) mode
Target 60 to 90 seconds, vertical. Use the export preset and the lint:
```
python3 vf.py lint --story stories/<name>.json --style stick --platform tiktok
python3 vf.py render --story stories/<name>.json --style stick --voice voice.wav --platform tiktok --out build/<name>
```
- `--platform tiktok|reels|shorts` exports 1080x1920 (upscaled from the 720x1280 render), high quality H.264, loudness target -14 LUFS (gate: within 2 LU), and the QA fails if the measured length is outside 60 to 90 s.
- `--music bed.wav` adds an optional music bed (you must hold the rights; none is shipped). It is looped, kept low, ducked under the voice, faded in and out.
- Lint warnings are craft advice, not errors: hook length, pacing, visual direction, end card, and audio/subtitle constraints. Do not mechanically force a new pose or prop onto every line.
- For emotional stories or stories with `visual_director: true`, a purposeful held image is valid when the image itself is doing dramatic work.
- Nothing here guarantees views; checks expose craft and production risks rather than predict reach.

## 3c. From plain text to a draft story, captions, loops
- `python3 vf.py draft --text brief.txt --out stories/x.json --template dialogue|listicle|before_after --cta "ابدأ بواحدة"` writes a stick story from plain lines (rule based, not AI): `Name: line` sets a speaker, `1. line` makes a numbered board in the listicle template, `قبل:` and `بعد:` set sad/happy in before_after. It picks props, moods, red words and zoom hits by keyword and ends with a question card. Treat it as a first draft: read it, run lint, edit the beats. Examples: archive/stories/example_brief_listicle.txt.
- `"captions": "karaoke"` lights each word as it is spoken. Word times are estimated from the phrase's speech span and word lengths, not aligned to phonemes; with a real voice it is close, but check a few lines.
- `"loop": true` cross-fades the last 0.7 s into the first frame so the video loops without a visible cut.
- `"progress_bar": true` works in stick and infographic/news (not tested in documentary).

## 4. QA gates
Automated (in `_qa.json`, all must hold):
- `automated_pass: true`
- `loudness_LUFS` within the target (generic -16 +/-1.5, platform presets -14 +/-2)
- `max_chars_per_sec` at most 21 (`fast_subtitles` empty), `duration_in_60_90` true for platform presets
- `black_segments: 0`, `freeze_segments: 0` (for stick, a hold of 4 s or more counts as frozen)
- `voice_lag_ms` near 0
Automated checks do NOT prove the video looks or sounds right. Also do these review steps; they are the agent's job, not the tool's:
- Open the contact sheet. Check: no text cut off, no figure overlapping a prop it should not, no empty frame where the story needs a picture, subtitles match the speech.
- If the subtitles drift from the voice: add `phrase_starts` (start second of each phrase, from your TTS or editor) and re-render.
- Never deliver on automated_pass alone when the contact sheet shows a problem.

## 5. Failure handling
| Symptom | Action |
|---|---|
| validate errors | fix the JSON as listed, re-run validate |
| doctor fails | install the named dependency, re-run |
| render times out | rerun with `--resume` |
| "phrase timing: silence-gaps" and subtitles late/early | provide `phrase_starts` |
| text too long / wraps over 2 lines | split the phrase |
| freeze or black segment reported | add a beat change (pose, prop, label) in the held section, or shorten it |
| loudness out of range | normalize the WAV before the render |
| anything else | save the console output and the `work/` folder, retry once, then report the exact error to the human |
Never edit files in styles/ or core/ to get a pass. Do not retry more than 3 times on the same error.

## 6. Delivery
Deliver the MP4 and contact sheet, plus a note stating: which voice was used (real or placeholder), the QA numbers, and the review items you checked. If the placeholder voice was used, say so; the video is a preview.

## 7. Content rules
Write original scripts, characters and scenes. The style is a look (dark background, one red accent, stick puppets, props that drop in); do not recreate another creator's story, characters or footage. Do not put secrets or tool names in the video or captions.


## Multi-format projects
Classify each new brief explicitly with `director.content_mode`: character narrative, cinematic documentary, data explainer, news analysis, spatial explainer, product visualization or abstract visual. Do not infer the mode from a keyword in the script. Use `--style auto` only after setting that metadata. For spatial scenes, change the world, object layout and camera when the visual idea changes. The current CLI uses one renderer for a complete output; it does not yet composite multiple renderer families within one MP4.
