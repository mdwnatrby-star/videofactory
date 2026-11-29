# Cinema crew

A film is made by a crew, not by one setting. `core/cinema/` has four departments. They run in this order on any story that has `"cinema": {...}` (the render applies them by itself), or by hand: `python3 vf.py cinema --story s.json --out directed.json --report shotlist.md`.

| Department | File | Does |
|---|---|---|
| Set / decor | `set_dept.py` | Splits the story into scenes (`cinema.scenes`: `from`, `world`, `light`, `place`), sets world and light per scene, dresses the set with props placed in depth (behind the actors). |
| Continuity | `continuity.py` | Keeps bodies at least 1.15 m apart, makes everyone face the speaker (the speaker faces `to`), nobody vanishes mid-scene (they stay, or walk out on the side away from the others, behind the group), new scenes are cuts (nobody walks across a cut), props stay clear of bodies, then audits the whole timeline for the smallest gap between two bodies. |
| Director | `director.py` | Chooses coverage per line from facts: scene start (establish), who speaks, who is addressed (`beat.to`), line length, `visual.intent`, mood. |
| Camera operator | `camera.py` | Turns coverage into camera specs: wide push, over-the-shoulder from the listener, reaction bust on the listener, singles that grow (medium to bust to face), low angle for a hard speaker, high pitch on a helpless one, pull-back two-shot to end. Hard cuts inside a line (`camera.cuts`, `at` is 0..1 of the line), no repeated setup. |

Renderer additions: shot sizes `bust` and `face`, `camera.cuts`, `camera.with` (two-shot), `camera.pitch`, `camera.dist`, `camera.cut` (hard cut at the line start), actor `jump` (appear or vanish with the cut) and `yaw` (profile blocking).

Limits: rule based, no AI. It does not judge acting. Mouths follow loudness, not words. The camera has no lateral tracking move yet.
