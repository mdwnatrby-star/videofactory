# Modern Stickman (the repo's cast identity)
The user's own text (Arabic, msg 36529193) is stories/cast/modern_stickman_identity_ar.txt. It is byte-identical to his message and must stay so. Do not paraphrase it.
Rig: modern_stickman/stick.py (line body, head, eyes, articulated fingers, clothes, shoes, 2-bone IK, grounded walk). Scene demo: modern_stickman/scene.py. Model sheet: modern_stickman/sheet.py.
Needs `pip install -r modern_stickman/requirements.txt` (pycairo needs libcairo on the system). The story renderer does not need it.
Render: `python3 modern_stickman/scene.py video OUT.mp4 --project P [--samir real.wav --lina real.wav]` (a real WAV drives mouth and brow emphasis; without one a placeholder tone is used).
Gate: a project with "style":"modern_stickman" in script.json is checked by core/org/style.py against stories/cast/modern_stickman_model_sheet.png. Only the user approves the sheet (`vf.py org style --quote "<his words>" --by NAME`). Editing the rig or cast after approval blocks the gate until a new sheet is approved.

## Characters and places are made by the installing agent (no per-character sign-off)
The owner approved the STYLE. That approval covers every character and place built inside it. The gate checks style, identity, a valid spec and a per-character spec hash, not a sign-off per character.
- **Character**: a short spec (see `stick.validate_spec`): `height` `width` `head`, `skin`, `hair` + `hair_style` (none buzz short bun ponytail long curly bald), `headwear` (none cap beanie hat hijab turban) + `hat` colour, `beard` (none stubble full goatee mustache), `garment` (jacket shirt coat robe dress), `top` `trim` `pants` `shoe` colours, `eyes` (round big small sleepy sharp), `accessories` (glasses scarf tie bag backpack), `role`. Put it in `script.json` under `"cast": {"zed": {...}}` and list it in `"characters"`, or add it to `stories/cast/modern_stickman_cast.json`, or make one from a number: `stick.seeded(seed)`. Starter library: abu_salem, noor, omar, sara. Sheet: `python3 modern_stickman/cast_sheet.py OUT.png`.
- **Place**: `places.spec("cafe", time="night", weather="rain", seed=3)`, or `places.spec("custom", indoor=True, wall="#223344", floor="carpet", windows=2, furniture=["bed","lamp"])`. Presets: room cafe office market street park rooftop desert. Times: day dawn dusk night. Weather: clear cloudy rain snow fog. Blocks: floors, walls, windows, back (buildings skyline trees stalls dunes), furniture, props, lamps. `places.blend(a, b, e, "fade"|"slide")` changes place between scenes. Sheet: `python3 modern_stickman/places_sheet.py OUT.png`. List places in `script.json` under `"places"` and the gate checks them.
- Same spec and seed always give the same picture. Render stamps record each character's spec hash; edit a character after a render and the gate asks for a new render.
- **Limits**: one face construction for everyone (variety is in hair, eyes, headwear, build, clothes); headwear is small at distance; furniture is drawn small next to the characters; flat colour, no realism; characters are not tinted by night light; quality varies with the seed, so LOOK at the frames.


## Story renderer
`python3 modern_stickman/story.py --project P --out out.mp4 [--list] [--seconds N]` renders a vf-script/1 project with Arabic karaoke captions. Voice WAVs go in `P/voice/NN.wav` (see START_HERE, Voice hook).
