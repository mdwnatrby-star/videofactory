# Modern Stickman (the repo's cast identity)
The user's own text (Arabic, msg 36529193) is stories/cast/modern_stickman_identity_ar.txt. It is byte-identical to his message and must stay so. Do not paraphrase it.
Rig: modern_stickman/stick.py (line body, head, eyes, articulated fingers, clothes, shoes, 2-bone IK, grounded walk). Scene demo: modern_stickman/scene.py. Model sheet: modern_stickman/sheet.py.
Needs `pip install -r modern_stickman/requirements.txt` (pycairo needs libcairo on the system). The story renderer does not need it.
Render: `python3 modern_stickman/scene.py video OUT.mp4 --project P [--samir real.wav --lina real.wav]` (a real WAV drives mouth and brow emphasis; without one a placeholder tone is used).
Gate: a project with "style":"modern_stickman" in script.json is checked by core/org/style.py against stories/cast/modern_stickman_model_sheet.png. Only the user approves the sheet (`vf.py org style --quote "<his words>" --by NAME`). Editing the rig or cast after approval blocks the gate until a new sheet is approved.
