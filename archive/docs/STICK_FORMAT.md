# Stick style format

Style id: `stick`. Vertical 720x1280, dark flat background, thin ground line, white stick puppets, one red accent, plain bottom subtitles.

A story needs: `phrases` (one per spoken sentence), `scenes: [{"type":"stick","from":0}]`, `cast`, and `beats` (one per phrase, or null to keep the previous picture).

Beat fields: speaker, hl, actors, props, label, clear, fade, big. Full list with allowed values: schemas/story.schema.json.

Rules of thumb
- Actors keep their last x, pose and mood; only list what changes. x is 0 (left) to 1 (right). First appearance needs x and dir.
- Props drop in by default. Use `clear` before a new group of props. Props stay until cleared.
- Use `label` at most every second beat, short text (1 to 3 words). `color: red` for the key idea.
- Keep the red accent rare: one `hl` word per few lines, hearts, clock, sun.
- End with a beat that has `big`: two lines, the second red, usually a question to the viewer.
- Poses: stand walk sit wave point hold offer slump kneel hands_up hug reach shrug hold_hand hand_up think facepalm cross_arms run cheer. Sit needs a desk or chair prop nearby for realism.
- Keep two figures at least 0.25 apart in x. Props near a figure overlap it; place them 0.15 or more away.
Example: archive/stories/demo_stick_reply.json.

End card: in the last beat set `big` and hide the actors with `{"id":"x","show":false}` and `clear: true` (see the last beat of the demo).

## v0.2 additions
- Beat `punch` (true/false): short zoom hit at the start of the line. On by default for beats with `hl`.
- Story `progress_bar: true`: thin red progress bar at the top.
- Built in: slow camera push-in over the video, small shake and dust when a prop lands, soft shadows, vignette, blinking, eyebrows by mood, breathing and speech nods.
- 60 to 90 s example: archive/stories/demo_stick_story_60s.json (original story, 35 lines).
- v0.3.1: karaoke word times now snap to envelope dips (`WT` in timing.js); override with `word_starts` (list of lists, N+1 times per phrase). Still an estimate, no speech recognition.
- v0.3: `captions: "karaoke"` (estimated word timing), `loop: true` (tail cross-fade), `vf.py draft` for rule-based first drafts, progress bar also in infographic/news.

- v0.3.2: new poses think, facepalm, cross_arms, run, cheer; new props phone, bulb, arrow (dir up|down, len), coin, warning, cross, tick, trophy.


## Visual Director and object interaction
See [VISUAL_DIRECTION.md](VISUAL_DIRECTION.md) for independent image meaning, camera framing, subtitle-free beats, expressive moods/gaze, and hand-attached props. Set `visual_director: true` to enable structural plan checks. New props: `bread`, `envelope`, `tie`, and `bag`; `props[].attach` anchors an object to an actor's `F` or `B` hand.

- v0.4: beat `weather` (`rain` or `none`, stays until changed). Prop `bubbles`: `{type:'bubbles', x, y, items:[{text, side:'out'|'in', delay, red}]}` chat bubbles stacked upward, each pops in at its delay (seconds after the prop appears). Camera shots now: wide .95x, medium 1.12x, close 1.65x, detail 2.2x, clamped so the view stays inside the scene.
