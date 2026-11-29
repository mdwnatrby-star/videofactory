# Main look: Expressive 2D Stickman

Target look for all new videos (story field `"look": "flat"`, style `stickman3d`).

- Flat colour fills, no paper texture, no hatching.
- Thick, uniform dark outlines on head, body and limbs.
- Big round head, big eyes with eyelids, pupils with a highlight, eye bags for tired or sad.
- Strong arched brows (angry, worried, sad, surprised, happy each have their own angle).
- Distinct mouths per mood: smile, smirk, frown, flat, worried wave, open (speech, driven by voice loudness).
- Sweat drop for worried, tired, shy.
- Clothed bodies: suit with shirt and tie (`outfit: suit`), coat, gown, abaya, robe. Hair, beard, glasses, hijab and props come from `cast.<id>.feat`.
- Hands with fingers.

`"look": "ink"` (hand-inked paper look) stays available as an alternate. Wobble is off by default in both.

Status: first version. Known limits: mouth shapes follow voice loudness, not words; the "open hands" pose reads as a hand at the face; the near-side coat/jacket hem has a visible seam at the hip; side views of dresses are a camera-facing shape.
