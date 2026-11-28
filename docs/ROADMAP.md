# Roadmap and status (single source of truth; update it with every change)

Goal (owner decision): ONE repo specialised in Stickman 3D vertical videos (stories, philosophy, explainers). Everything else is support. One branch (main). 60 to 90 seconds is a common target, not a content restriction. Virality cannot be guaranteed; the project builds craft and production reliability.

## Style status
| Style | Status |
|---|---|
| stickman3d | PRIMARY. Rigged 3D stickman (capsule/sphere body, blinking face, 29 poses incl. fall), 3D props, 5 sets (studio, void, street, room, field), light moods, 3D rain, camera rig (wide, medium, close, detail, low, over-shoulder, push/pull, orbit, auto group framing, edge clamp). Reads the stick story format. First version: faces and clothing are simple, no sound effects, motion between poses is interpolated only. |
| stick | Legacy 2D fallback. Karaoke captions, loop, punch zooms, progress bar, 28 poses, 27 props, visual director layer (camera, gaze, attached props), audit. |
| documentary | Works (WebGL, slow). Missing: punch, lint hooks, transitions parity, progress bar untested. |
| infographic | Works. Progress bar only; missing punch and transitions parity. |
| news | Starter (about 40 lines). |
| spatial3d | Procedural mesh renderer with multiple worlds, perspective camera and object motion; needs visual regression and frame review. |

## Known gaps (honest)
1. The CLI selects one renderer for a complete video. Per-shot switching between different renderers/compositing is not implemented.
2. Spatial3d is a lightweight polygon-mesh renderer, not a full DCC, physics, or character-animation system.
3. Automatic routing uses explicit project metadata; it does not infer creative intent from prose.
1. Voice: only a placeholder tone is verified. No full video has been watched or heard by a person. Real voice file needed to judge pacing and emotion.
2. Camera framing in the stick style: FIXED in this round (stronger close/detail zoom, horizontal edge clamp, picture raised when zoomed so feet clear the subtitle). Remaining: props or minor characters near the world edge can still be partly cut (e.g. the child next to the school door); needs per-beat framing review.
3. Karaoke word timing is estimated from loudness dips, not aligned to speech.
4. No music or sound effects shipped (copyright). Rain, phone, tap effects could be generated.
5. Lint and audit are structural. They cannot judge feeling.
6. Emotional visuals: rain (`weather: rain`) and chat bubbles (`bubbles` prop) now exist. Still missing: crowd silhouettes, window/room scenes, richer faces for close-ups, sound effects.
7. Tests cover validation and audit only; no render regression tests.

## Priorities
0. Stickman 3D: judge motion at full frame rate (only frames inspected so far), richer faces/hands, clothes and hair, more sets (school, home, crowd silhouettes), contact (hand on object, hug), real-voice proof. (Generated ambience, rain, footsteps, thud, rustle: done, not yet heard by a person.)
1. Render the spatial3d proof and inspect several distinct worlds, camera moves and object scales.
2. Add render regression tests/contact-sheet comparison across all visual languages.
3. Continue Stick framing and performance refinement without letting it define every format.
4. Improve documentary/infographic/news parity and transitions.
5. Add per-shot cross-renderer compositing only after renderer interfaces and regression tests are stable.

## How to hand this to an agent
Point it at `AGENTS.md`. It lists what to read, the checks to run, and the honesty rules.
