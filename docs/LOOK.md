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
Second pass fixed: turn_away no longer throws an arm across the face, gown bodice notch smoothed, gown/tie `sash` and `tie` colours now reach the renderer (style.js actor builder dropped them), abaya sleeves run to the wrist, hijab neck tube slimmer, seated coats drape a panel over the thighs instead of a dark crease, Layla has a bun and a plum shawl so she no longer matches Nour (`feat.shawl`, `feat.shawlColor`).
Known weak spots, not fixed: no true back view (the face always turns toward the camera), turn_away is only a mild turn now, the shawl reads a little lumpy at bust, Hakim's beard and hat mesh are hard-edged at the face shot, Murad/Hakim/Gharib are all knee coats told apart by hat, beard, hood, seated coat panel is a slanted flap, hijab outline is still a thick ring.

## Cast feat keys (default cast redesign)
`shoe` boot colour, `puff` gathered sleeves, `coatLen` coat length (0-1), `vest` vest colour, `hem` dress length, `buttons` button line and V-neck, `beard: long`, `hair: wavy`, `capColor`, accent `flatcap`. Moods now include `laugh` and `cry`. Check any cast change with `python3 qa/audit_wardrobe.py <id> out.png`.
