# Crew loop (for agents)

The crew is a loop, not a pipeline. Writers, voices, set, continuity, director and camera pass notes to each other, and the showrunner decides when a cut is ready. Machine-readable map: `python3 vf.py crew`.

## One round
1. Writers: `vf.py write check`, compile.
2. Voices: record each line (`vf.py write voices`), keep one WAV per line. Real durations drive everything after this.
3. Cinema crew films the story: set, continuity (spacing, exits, cuts), director (coverage per line), camera (setups, cuts). Writers talk to the crew through fields: `to`, `intent`, `subtext`, `action`, `present`, `coverage`.
4. The crew talks back: `core/cinema/review.py` reads the film and returns notes to the writers.
5. The showrunner (`core/showrunner.py`) checks length against the target and may tighten pauses.

Run one round: `python3 vf.py showrun --script S --wavs 01.wav ... 14.wav --out-dir DIR --round N` (no `--wavs`: length is estimated from voice pace). Output: `DIR/roundN.json`, `DIR/story.directed.json`, `DIR/voice.wav` (joined track with the tightened pauses). Exit code 0 ready, 2 needs revision.

## Note format
`{from, to, level, code, beat, msg, suggest}`. `level`: `note` (advice), `blocker` (cannot ship), `error` (script invalid). `from`: director, continuity, set, camera, producer, writers. `beat` is 0-based or null.

| code | from | meaning | what the writer can do |
|---|---|---|---|
| long_line, long_solo_line | director | line too long to cover, or nobody to cut to | split, add a listener, add an action beat |
| monologue_streak | director | 3 lines in a row with one person alone | add a second person or object, change place or time |
| same_speaker_run | director | 3 lines by one speaker in one scene | let the other react |
| slow_cutting | director | average setup over 5 s | shorter lines, more speaker changes |
| hint_ignored | director | `coverage` hint cannot be filmed | remove it or add the second character |
| exit_added, kept_in_scene | continuity | a person had to walk out, or could not vanish | write it into the action |
| same_look, light_not_visible | set | two scenes look the same; light invisible in the flat look | change place or light, say night in the line |
| too_long, too_short | producer | outside the target (default 60-90 s) | cut or add speech |

## Authority
- The producer may change only pauses (lead-in, gap, tail), never below lead 0.3 s, gap 0.32 s, tail 1.0 s. It records every change under `applied`.
- Words, order, characters and scenes are changed only by the writing agent or the user. Notes are advice, not orders.
- If a note conflicts with the user's instruction, the user wins. If intent is unclear, ask the user; do not assume.

## Revision rounds
Edit the script, re-record only the lines whose text changed, run the next round with `--round N+1`. Stop when `status` is `ready` and no `blocker` remains, then render the story from `story.directed.json` (set `"cinema_applied": true` in a copy if you render the directed file) with `DIR/voice.wav`.

## Limits
Notes come from structure and timing, not from taste. QA is automated; nobody here watches playback or listens.
