# Changelog

## Unreleased
- Add explicit per-scene visual-language routing, shared-timeline hybrid rendering and a mixed-engine proof fixture.
- Separate the documentary WebGL canvas for compositing with Canvas2D renderers; add per-scene audio cues for hybrid exports.
- Give spatial3d its own square pyramid mesh and correct primitive face winding/back-face handling.
- Add a multi-format director with explicit content modes and `--style auto` routing; no prose-keyword guessing.
- Add procedural spatial3d geometry, eight world presets, perspective camera moves and object motion.
- Add spatial3d validation, a non-story network explainer fixture and automated test coverage.
- Stick camera: stronger close/detail zoom, edge clamping, picture raised when zoomed, infinite ground line. Beat field `weather: rain|none` (rain overlay), prop `bubbles` (chat bubbles that pop in). New `stories/demo_stick_bubbles.json`; end card for the emotional proof split into 3 lines. Test for weather/bubbles validation.
- Merged PR #1: visual-direction layer for Stick (per-beat `visual` block, camera shot/focus/move, gaze, hand-attached props, `vf.py visual-audit`, tests, CI).
- Added emotional proof story `stories/emotional/khubz_ummi_visual.json` (placeholder tone voice, visual proof only).
- Added AGENTS.md, CONTRIBUTING.md, PR template, docs/ROADMAP.md.

## 0.3.x
- Emotional story guide and lint; three fictional Arabic scripts (stories/emotional/).
- New poses (think, facepalm, cross_arms, run, cheer) and props (phone, bulb, arrow, coin, warning, cross, tick, trophy).
- Karaoke word times snap to voice-envelope dips; `word_starts` override.
- `vf.py draft` (dialogue, listicle, before_after), karaoke captions, loop ending, progress bars.

## 0.2
- Platform presets (tiktok, reels, shorts), retention lint, music hook, loudness chain, stick style v0.2.

## 0.1
- Core renderer, validation, four styles (documentary, infographic, news, stick), audio, QA.
