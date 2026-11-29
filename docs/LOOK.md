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

## Wardrobe audit (qa/audit_wardrobe.py)
`python3 qa/audit_wardrobe.py <cast_id> OUT.png` renders real frames of one cast member: 5 shot sizes, side and back views, 8 poses. Look at it before you ship a new outfit or hero. Last audit (10 cast members) fixed: dress outfit drawn as a capsule with a leg through it (Layla and Umm Salem now use the gown), cane cutting through the head on raised hands, oversized beard polygon, scarf blob in busts, bald Murad (library now matches his story look).
Known weak spots, not fixed: no true back view (the face always turns toward the camera), `turn_away` shows an arm across the face, a small notch on one side of the gown bodice and coat shoulders in close-ups, abaya sleeves end above the wrist, the gown sash colour is not applied (`sash` key ignored), Layla and Nour share the long-hair gown silhouette and differ mostly by colour, seated coat skirts show a dark crease across the thighs.
