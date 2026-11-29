# Changelog

- Modern Stickman: the user's own identity text (stories/cast/modern_stickman_identity_ar.txt), a line-body rig with eyes, fingers, clothes and shoes (modern_stickman/), an approved model sheet and a style gate (`vf.py org style`, core/org/style.py). Repo tidied: short README, docs index, old looks and obsolete docs moved to archive/ (nothing deleted).

- Enforced production chain: `vf.py org next|check|review|cast`; hand-off hashes between roles; new roles writers, planner, animator, camera, sound, character_fidelity; produce/render refuse past a missing gate; publisher needs the human approval; default cast lock (hakim, layla) with side-by-side review (`qa/fidelity_sheet.py`). Template script now uses the default cast.

## Unreleased
- New look `"look": "pen"` (pencil-line ink): thin wobbling outlines, light cross-hatch, warm paper background, small natural eyes with brows, wrinkles (`feat.wrinkles`), lashes (`feat.lashes`), side hair (`feat.sideHair`), flowing long beard and strand-drawn wavy hair. Code in `styles/stickman3d/libpen.js`. Default look unchanged.
- Default cast redesign: Hakim is now an old man (flat cap, long white beard, long grey coat over vest, cane, brown boots) and Layla a girl in a red button dress with sash, gathered sleeves and long wavy black hair. New moods `laugh` and `cry` (registered in schemas and validate.py). New cast feat keys: `shoe`, `puff`, `coatLen`, `vest`, `hem`, `buttons`, `beard: long`, `hair: wavy`, `capColor`; accent `flatcap`. Reference drawings are not in the repo. Audit: `python3 qa/audit_wardrobe.py <cast id> out.png [panel,list]`.
- stickman3d ink look v2: hand shapes by pose (pointing index, fist, open, relaxed; per pose table `HANDS` in rig.js), hand-drawn line wobble that re-rolls about 8 times a second (`S3.boil`), clothed bodies (shirt torso, sleeves, trousers, shoes, optional `outfit: "robe"`; cast keys `top`, `legs`, `outfit`), bigger heads, hand-drawn boulders (`S3.rock`), new `cliff` world (stone wall, rope ladder, hand winch with a hanging stone), new story `stories/philosophy/alhajar_walmirfaa.json` (about 60 s with the placeholder voice).
- stickman3d ink look (`"look": "ink"`): paper texture, outlines, hatching, continuous limbs, hands with fingers, expressive eyes and brows. Also fixed the cap brim drawn on the floor.
- stickman3d redesign (look): slim stick build (thin spine and limbs, no fleshy torso or hip blobs, no joint balls), clean off-white figures, softer coloured light so skin no longer turns pink or blue, smaller mouth, bigger eyes, accents cap and scarf, face turns toward camera with centred two-dot face and tiny mouth line, no hand balls to tell characters apart.
- stickman3d audio: generated ambience per world (street, room, field, studio, void), rain bed, footsteps for walk/run, thud for fall, cloth rustle for hug, coin and door foley. No samples, deterministic. Placeholder voice only; not heard by a person.
- New philosophical test story `stories/philosophy/ma_la_tamlik.json` (fiction, 36 s placeholder).
- Fix: over-shoulder cuts are hard cuts (the 0.7 s camera blend flew through the bodies). Re-inspected frames: clean.
- Fix: visual audit now accepts `low` and `over_shoulder` shots (renderer already supported them).
- Merged the multi-format director and spatial3d renderer (hybrid per-scene styles). CI now runs on main and PRs only.
- New primary style `stickman3d` (docs/STICKMAN3D.md): rigged 3D stickman, 3D props and sets, light moods, 3D rain, camera rig; `fall` pose; beat fields `world`, `light`, actor `z`, camera `angle`/`orbit`/`from`/`tight`. `character_narrative` now routes to stickman3d; `legacy_stick_2d` routes to stick.
- Add explicit per-scene visual-language routing, shared-timeline hybrid rendering and a mixed-engine proof fixture.
- Separate the documentary WebGL canvas for compositing with Canvas2D renderers; add per-scene audio cues for hybrid exports.
- Give spatial3d its own square pyramid mesh and correct primitive face winding/back-face handling.
- Add a multi-format director with explicit content modes and `--style auto` routing; no prose-keyword guessing.
- Add procedural spatial3d geometry, eight world presets, perspective camera moves and object motion.
- Add spatial3d validation, a non-story network explainer fixture and automated test coverage.
- Stick camera: stronger close/detail zoom, edge clamping, picture raised when zoomed, infinite ground line. Beat field `weather: rain|none` (rain overlay), prop `bubbles` (chat bubbles that pop in). New `archive/stories/demo_stick_bubbles.json`; end card for the emotional proof split into 3 lines. Test for weather/bubbles validation.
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

## Unreleased (local)
- Cold-start: docs/START_HERE.md, setup.sh, `vf.py selfcheck`, `vf.py produce`; legacy docs and stick demos moved to archive/ (not deleted).
- Org chart: core/org (roles, three gates, director sign-off in signoff.json, verdict loop), `vf.py org`, docs/ORG_CHART.md. Publisher and analyst are contract-only stubs.
- Cinema crew (core/cinema, docs/CINEMA.md, `vf.py cinema`): set, continuity, director, camera. Renderer: camera cuts, bust/face shots, two-shot, jump cuts, profile yaw, sad/worried brow fix, stool instead of boulder in flat look.
