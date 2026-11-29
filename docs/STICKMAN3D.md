# Stickman 3D (primary style)

Style id: `stickman3d`. A rigged 3D stickman acting in 3D sets, lit and filmed by a camera rig. It is drawn by code on Canvas2D in headless Chrome (no GPU, no model files), so it is deterministic and renders on any machine. The legacy 2D `stick` style stays in the repo as a fallback.

Honest limits: the figure is made of shaded capsules and spheres (no skinning, no cloth, no imported models). Faces are simple (two eyes, brows, a mouth, blinking). Feeling comes from pose, framing, light and timing, not from detailed faces.

## Ink look (`"look": "ink"` at the top of the story)
Original hand-inked sketch look on warm paper: paper texture and vignette, dark outlines on every shape, hatch shading on darker faces and balls, continuous outlined limbs, hands with four fingers and a thumb, outlined eyes with pupils that follow `gaze`, brows by mood, small mouth lines. Light moods stay (paper darkens a little) but the coloured tint is off. Same story format, same poses and camera. Honest limits: it is procedural vector drawing, not a hand-drawn illustration. Line weight is uniform, hatching is regular, there is no wobble or per-frame boil, hands are one fixed design, bodies are thin sticks, and faces are eyes, brows and a mouth only.

## Story format
Same file as the 2D stick format (`phrases`, `cast`, `beats`, `scenes: [{"type":"stick","from":0}]`), so an existing stick story renders in 3D with `--style stickman3d`. See `archive/docs/STICK_FORMAT.md` and `docs/VISUAL_DIRECTION.md`. New 3D fields:

| Where | Field | Values |
|---|---|---|
| scene or beat | `world` | `studio`, `void`, `street`, `room`, `field`. Stays until changed. |
| beat | `light` | `day`, `warm`, `cold`, `dusk`, `night`, `dim`. Blends over about 1.2 s. |
| beat | `weather` | `rain` (real 3D rain streaks, ripples on the ground), `none` |
| actor | `z` | -1 (far) to 1 (near): depth position. `x` 0..1 maps to about 4.2 m. |
| cast entry | `color` | body colour, for example `#d9c7a8`; `accent: "clip"` adds a red hair clip |
| `visual.camera` | `shot` | `wide`, `medium`, `close`, `detail`, `low`, `over_shoulder` |
| | `move` | `hold`, `push`, `pull` (dolly in or out over the beat) |
| | `focus` | actor id or prop id the camera looks at |
| | `angle`, `orbit` | camera yaw in degrees; `orbit` adds a slow arc across the beat |
| | `from` | for `over_shoulder`: the actor whose shoulder the camera sits behind (`focus` is the one looked at) |
| | `tight` | true to stop the automatic widening that keeps nearby actors in frame |

Camera rig behaviour: wide and medium shots widen on their own so close companions stay in frame; the view is clamped to the set; cuts between beats blend over 0.7 s; the focus head is checked at render time and a `framing` warning lands in the QA report if it leaves the safe area.

## Pose library
stand (idle), walk, run, sit (a seat appears under the figure), point, think, hug, fall, wave, hold, offer, slump, kneel, hands_up, reach, shrug, hold_hand, hand_up, facepalm, cross_arms, cheer, withdraw, hesitate, protect, open_hands, lean_in, listen, turn_away, reach_back. A pose is 10 sagittal angles plus 2 sideways arm spreads (`styles/stickman3d/rig.js`). Moods: neutral, sad, happy, worried, angry, relieved, shy, tired. Gaze: forward, away, toward, down, up.

## Props (3D)
desk (with chair), calendar, clock, stack, heart, frame, jar, sun, scale, laptop, spotlight, door (ajar), board, chairs, phone, bulb, arrow, coin, warning, cross, tick, trophy, bread (loaf with scoring), envelope, tie, bag, bubbles (chat), text. `attach: {actor, hand: "F"|"B", dx, dy}` ties a prop to a hand.

## Files
`styles/stickman3d/lib3d.js` projection, lighting, primitives, painter's-algorithm sorting, ground and grid. `rig.js` skeleton, poses, face. `props.js`, `worlds.js`, `style.js` timeline, camera rig, rain, light, captions.

## Try it
```
python3 vf.py render --story stories/demo_stickman3d_poses.json --style stickman3d --placeholder-voice --out build/poses
python3 vf.py render --story stories/emotional/khubz_ummi_3d.json --style stickman3d --placeholder-voice --platform tiktok --out build/khubz3d
```
A 60 to 80 s video takes about one to two minutes on 2 cores (`--jobs 2`).

## Ink look v2 additions
- Hands follow the pose: pointing (index out), fist, open, relaxed. Table `HANDS` in `rig.js`.
- Line wobble: outlines of limbs and heads drift a little and re-roll about 8 times a second, so the drawing "boils" like hand-inked animation. Fills do not wobble.
- Bodies: shirt torso, sleeves, trousers and shoes. Cast keys `top`, `legs` (hex colours) and `outfit: "robe"` (long robe). Default shirt colours are picked per character.
- `cliff` world: stone wall of hand-drawn boulders, rope ladder, hand winch with a hanging stone.
- Honest limits: the winch is still a simple frame, legs are cropped by the subtitle in close-ups, poses are the same joint rig (no cloth folds), the wobble is regular noise, not an artist's line.
