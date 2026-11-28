# Roadmap and status (single source of truth; update it with every change)

Goal: professional 60 to 90 s vertical videos (viral-style formats and emotional stories with a happy ending) on TikTok and other platforms. Virality cannot be guaranteed; the project builds the craft that supports retention and honest storytelling.

## Style status
| Style | Status |
|---|---|
| stick | Main style. Karaoke captions, loop, punch zooms, progress bar, 18 poses+, 30 props, visual director layer (camera, gaze, attached props), audit. |
| documentary | Works (WebGL, slow). Missing: punch, lint hooks, transitions parity, progress bar untested. |
| infographic | Works. Progress bar only; missing punch and transitions parity. |
| news | Starter (about 40 lines). |

## Known gaps (honest)
1. Voice: only a placeholder tone is verified. No full video has been watched or heard by a person. Real voice file needed to judge pacing and emotion.
2. Camera framing in the stick style: in the first emotional proof (khubz_ummi_visual) close and detail shots left figures off-centre or cut at the frame edge, and tiny figures in wide shots. Needs fixing (see priorities).
3. Karaoke word timing is estimated from loudness dips, not aligned to speech.
4. No music or sound effects shipped (copyright). Rain, phone, tap effects could be generated.
5. Lint and audit are structural. They cannot judge feeling.
6. Missing visuals for emotional stories: rain, message bubbles on a phone, crowd silhouettes, real close-up scale.
7. Tests cover validation and audit only; no render regression tests.

## Priorities
1. Fix stick camera framing (focus centring, close/detail scale, edge clamping), then re-render the proof and review frames.
2. Real-voice proof of one emotional story, reviewed by a person.
3. Emotional kit: rain, phone bubbles, silent beats, generated sound effects.
4. Documentary and infographic parity; render regression test.

## How to hand this to an agent
Point it at `AGENTS.md`. It lists what to read, the checks to run, and the honesty rules.
