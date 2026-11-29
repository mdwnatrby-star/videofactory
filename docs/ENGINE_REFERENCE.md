# Video Factory

**Told to "install this repo and show a sample of your work"? Your sample must be your own original video, never the shipped example or template. Run `./setup.sh`, then follow `docs/START_HERE.md` (own idea, script, heroes, voices, gates, honest limits note).**

**New agent with a terminal? Run `./setup.sh`, then read `docs/START_HERE.md`. It goes from clone to a first video in a few commands and sets the story, hero and dialogue quality bar.**

**Working on this repo (human or agent): start with `AGENTS.md`, then `docs/ROADMAP.md`.**

Makes vertical (720x1280, 24 fps) narrated short videos from a story file plus a voice WAV, entirely on the command line, with no GPU.
Each frame is drawn by code in headless Chrome (WebGL or Canvas2D), then ffmpeg encodes video and a synthesized, ducked sound bed is mixed under the voice.
Built for Arabic (right-to-left, shaped text), works with any text.

**Identity: this is a Stickman 3D video repo.** The primary style is `stickman3d` (a rigged, lit 3D stickman with a camera rig, docs/STICKMAN3D.md) for stories, philosophy and explainers. The older 2D `stick` style is kept as a legacy/fallback. The other languages below are support styles.

Visual languages are distinct production choices: `stickman3d` (primary: 3D stickman actor), `stick` (legacy 2D), `documentary` (cinematic layered environment), `infographic` (data and systems), `news` (broadcast/editorial), and `spatial3d` (procedural 3D objects and environments). Use explicit `director.content_mode` metadata with `--style auto` when the right language should be selected from the project brief. See archive/docs/DIRECTOR_AND_SPATIAL3D.md. Agent runbook: docs/START_HERE.md.

## Requirements
- Linux, Python 3.10+, Node.js 22+ (no npm packages; required for the built-in WebSocket client in core/cdp.mjs), ffmpeg with libx264/aac, Google Chrome or Chromium (set `CHROME_BIN` if it is not `google-chrome`).
- `pip install -r requirements.txt` (numpy, scipy). Exact tested versions are in `VERSIONS.txt`.
- Check: `python3 vf.py doctor`
- Fonts are bundled in `fonts/` (see LICENSES.md). Chrome loads them from there, nothing needs installing system-wide.
- Speed on 2 CPU cores, software WebGL: documentary about 2.5 frames/s, infographic and news about 15 to 40 frames/s. A 30 s documentary takes about 5 minutes.

## Quick start (stickman3d stories)
```
./setup.sh
python3 vf.py produce --script stories/scripts/firaq_bisabab_alab.script.json --out-dir build/example
```
Older styles:
```
pip install -r requirements.txt
python3 vf.py doctor
./archive/run.sh stories/demo_transit.json infographic --placeholder    # test run, tone instead of speech
./archive/run.sh stories/mira.json documentary my_voice.wav              # real voice
```
Outputs in `build/<story>_<style>/`: `<story>_<style>.mp4`, `_qa.json` (automated checks), `_contact.png` (contact sheet, 1 frame per second), and `work/` (frames, timing, mixed audio).
Long renders can be interrupted. Re-run the same command with `--resume` to render only the missing frames.
Preview a few frames only: `python3 vf.py render ... --frames 0:48` (skips QA).

## Folder structure
```
vf.py                 CLI: voice -> timing -> frames -> audio -> mp4 -> QA -> contact sheet
archive/run.sh        legacy shortcut (see archive/)
core/common.js        math, easing, canvas helpers, Arabic line wrap, vector icons
core/engine.js        story + timing -> scene timeline, cues, subtitles, text overflow flags
core/gl3d.js          WebGL2 mini engine for the documentary style (perspective layers, DoF, bloom, grain, motion blur)
core/cdp.mjs          drives headless Chrome over its debugging port, saves frames (resumable)
audio/timing.py       loudness envelope + phrase start estimation from silence gaps
audio/mix.py          loudnorm voice, synthesized pads/wind/ticks/whooshes/booms/pops, envelope ducking, soft limit, final loudnorm
audio/placeholder.py  speech-like tone for tests
qa/qa.py              ffprobe, loudness, true peak, voice sync lag, freeze/black detection, text overflow, contact sheets
styles/<name>/style.js  one renderer per visual language (including spatial3d)
stories/*.json        story specs (phrases + scenes)
assets/               images used by stories
fonts/                bundled Arabic fonts + notice
docs/                 SCENE_TYPES.md, NOT_TRANSFERABLE.md
```

## Make a new video
1. Record or generate narration as a WAV. Leave a short pause (about 0.3 s) between phrases.
2. Copy `stories/demo_transit.json`. Edit `phrases` (one string per subtitle line, in spoken order). Then edit `scenes`: each scene has a `type`, a `from` (index of the phrase where it starts) and the fields for that type (see `archive/docs/SCENE_TYPES.md`).
3. Optional: a portrait image for `assets.backdrop` (documentary hub scene).
4. `./archive/run.sh stories/mine.json documentary narration.wav`
5. Open `<name>_<style>_qa.json`: `automated_pass` must be true and `text_overflow_flags` empty. Then open the contact sheet and, most important, watch and listen to the MP4. Automated checks do not replace that.
If the story has N phrases, the voice must contain N phrases. If phrase starts look wrong in the sheet, check `work/timing.json` (`method` says `silence-gaps` or `proportional`).

## Add a style
1. Create `styles/<name>/style.js`. Set `window.STYLE = { async init(){...}, render(t){...} }`. `render(t)` must draw everything for time `t` seconds synchronously onto `#c`.
2. Globals you can use: `STORY`, `SC` (scenes with `t0,t1,d,cue(f)`), `CUTS`, `NS`, `PT`, `ENV`, `DUR`, `FPS`, `phraseIdx(t)`, `shotIdx(t)`, `subLines(ctx,t,maxw,size,font)` (subtitle lines, flags overflow), `envAt(t)` (voice loudness 0 to 1.2), helpers in `core/common.js`. Use `getContext('2d')` for Canvas2D, or `new GL3D(canvas)` for WebGL (WebGL needs the canvas not to have a 2D context, so choose one per style).
3. Implement all scene types (unknown type should throw in `init`).
4. Add the style name to `STYLES` in `vf.py`. If `gl3d.js` is needed, add the style to `need_gl` in `page_html`. Add a sound profile branch in `audio/mix.py`.

## Add a scene type
Add the type to every style (`PREP`/`SHOT` in documentary, `SCN` in infographic, `bullets()`/`heading()` in news), document it in `archive/docs/SCENE_TYPES.md`, and add sound cues in `audio/mix.py` if wanted.

## Add or swap an engine
- Render engine: `core/cdp.mjs` only needs `page.html` exposing `window.ready` (promise) and `render(t)`. Replace it with any frame renderer that writes `%05d.jpg` into the frames folder.
- Audio engine: `audio/mix.py: build(story, timing, voice_norm, style, out_wav, tmp)` must write a mono 48 kHz WAV.

## Known limits
- Phrase timing is estimated from silence, not word-aligned.
- Fonts: Noto Kufi has no glyphs for `! : « » •`; Chrome falls back to another font for them, so avoid them in key headlines.
- The documentary council backdrop has a slight green cast in the windows (property of the image). The tint is reduced but not removed.
- No GPU, so documentary is slow. Resolution is fixed at 720x1280 in the code (W, H in `core/common.js` plus `#c` size in `vf.py`).
- See `archive/docs/NOT_TRANSFERABLE.md` for what is not included (voice and image generation).

## v0.2: short vertical videos (60 to 90 s)
`./archive/run.sh archive/stories/demo_stick_story_60s.json stick my_voice.wav` with `PLATFORM=tiktok` for a 1080x1920 export at -14 LUFS, `python3 vf.py lint ...` for retention advice, `MUSIC=bed.wav` for an optional music bed. See archive/docs/AGENT_GUIDE_LEGACY.md section 3b.


## Independent visual direction (Stick)
Set `visual_director: true` and add `visual.intent`, `visual.subtext`, and `visual.action` to each authored beat. The image layer should add meaning rather than illustrate the spoken line. Camera framing, subtitle-free beats, expressive gaze/moods, and hand-attached props are supported. Run `python3 vf.py visual-audit --story stories/my_story.json` for structural coverage. This audit does not judge emotional meaning; final mute/image-only/full-playback review remains required. See [docs/VISUAL_DIRECTION.md](docs/VISUAL_DIRECTION.md).


## Multi-format director
The factory is not limited to narrated stories. Project modes include character narrative, cinematic documentary, data explainer, news analysis, spatial explainer, product visualization and abstract visual work. Add `director.content_mode`; `--style auto` routes from explicit metadata and stops rather than guessing when that metadata is missing. The `spatial3d` renderer creates procedural 3D meshes and allows a different world and camera for each shot. Read [archive/docs/DIRECTOR_AND_SPATIAL3D.md](archive/docs/DIRECTOR_AND_SPATIAL3D.md).


## Mix visual languages within one video

Set `visual_language` on individual scene objects to mix `stick`, `documentary`, `infographic`, `news`, and `spatial3d` in one render. Scene-level declarations override the project fallback. The renderer is selected from explicit scene metadata, never inferred from narration. All selected scenes retain one phrase timeline, one narration track, one continuous audio mix and one final export. Documentary WebGL renders to its own canvas and is composited into the shared output. Renderer changes currently use direct cuts, not cross-renderer dissolves.
