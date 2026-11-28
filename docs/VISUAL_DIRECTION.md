# Visual direction: make the image carry its own meaning

The Stick renderer is an execution engine, not a human-feeling generator. The authoring agent must design the visual idea. The factory validates plan structure and renders selected controls; it cannot certify that a scene is moving, subtle, or understood.

## Governing rule

**Do not illustrate the spoken sentence. Stage the information the sentence cannot say.**

A useful beat has two layers:
- Spoken layer: what the narrator or character says.
- Image layer: what the viewer infers from action, distance, gaze, posture, an object, framing, or a deliberate absence.

If both layers communicate exactly the same fact, the image is probably functioning as subtitles with a body attached.

## Story JSON

Set `"visual_director": true`. Each authored, non-null Stick beat must contain:

```json
"visual": {
  "intent": "withhold",
  "subtext": "He is hiding the dismissal letter from the person who already knows.",
  "action": "He folds the letter and keeps it under his palm.",
  "composition": "Leave space between the two figures; keep both visible.",
  "camera": {"shot": "medium", "focus": "kareem", "move": "hold"}
}
```

- `intent`, `subtext`, and `action` are production directions, not rendered text.
- `composition` describes blocking, negative space, silhouette, scale, or visual metaphor.
- `camera.shot`: `wide`, `medium`, `close`, or `detail`.
- `camera.focus`: a cast id or a declared prop id.
- `camera.move`: `hold`, `push`, or `pull`; `duration` is in seconds.
- `camera.x` and `camera.y`: optional normalized focal coordinates from 0 to 1.
- `hide_subtitle: true`: suppresses the spoken subtitle for a deliberately visual-only beat.

The renderer applies camera framing and subtitle suppression. It does not derive staging from prose notes: the directing agent must still specify actors, poses, gaze, and props.

## Body language

Additional poses: `withdraw`, `hesitate`, `protect`, `open_hands`, `lean_in`, `listen`, `turn_away`, and `reach_back`.

Mood values: `neutral`, `sad`, `happy`, `worried`, `angry`, `relieved`, `shy`, `tired`.

Gaze values: `forward`, `away`, `toward`, `down`, `up`.

These controls are not substitutes for directing. Two characters both marked `sad` may behave differently: one avoids eye contact while the other keeps looking toward them.

## Objects must participate in the action

Props can attach to a character's front or back hand:

```json
{
  "id": "letter", "type": "envelope", "enter": "none",
  "attach": {"actor": "kareem", "hand": "F", "dx": 0, "dy": -12, "rotation": -8}
}
```

New narrative props: `bread`, `envelope`, `tie`, and `bag`.

The same prop id may be declared again in a later beat with a different attachment to stage a hand-off. The earlier instance fades while the new state enters. This is not a physics simulation: finger grip, weight, collisions, and inverse kinematics are not implemented.

## Pacing and emotional restraint

- A held image is valid when the viewer needs to notice a contradiction, wait for a response, or read a gesture.
- Do not force a pose, prop, zoom, red word, or cut onto every spoken line.
- Place the turning action where the story earns it; do not spend camera punches as decoration.
- Reuse a meaningful object from the opening in the ending, but change its meaning through character action.
- Use red rarely in emotional stories. Quietness is useful when it creates anticipation or recognition.

## Required review

Run:

```bash
python3 vf.py visual-audit --story stories/my_story.json
python3 vf.py lint --story stories/my_story.json --style stick --platform tiktok
python3 vf.py validate --story stories/my_story.json --style stick
```

The audit reports direction coverage and structural/reference problems. It does not score emotional quality.

Then perform three separate reviews:
1. **Mute and hide subtitles:** can the viewer still read a meaningful action, relationship change, or emotional contradiction?
2. **Image only:** does the composition add information the spoken line does not state?
3. **Full playback:** does the voice add context or inner meaning rather than narrate the obvious image?

Manually check continuity: an object must not jump between hands, vanish without cause, or change position without an authored action. The audit cannot yet inspect those rendered facts.

## Limits stated honestly

This update adds expressive pose/gaze options, hand-attached prop rendering, camera framing controls, and structural plan checks. It does not add an LLM, automatic screenplay understanding, full inverse kinematics, physical simulation, or automated judgment of emotional truth. Visual quality still depends on the directing agent and final playback review.
