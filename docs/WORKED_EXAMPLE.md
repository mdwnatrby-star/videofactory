# REFERENCE ONLY, DO NOT DELIVER. Worked example: "فراق بسبب الأب" (separation caused by the father)

Brief from the user: two lovers are separated by the girl's father. Sample, 45-60 s, three voices.

This is a shipped example for learning the flow. Your sample must be your own idea. Never render and hand this one over as your work.

1. Idea in one line (`logline`): the young man answers refusal with dignity and work; years later the father softens. Theme: love that respects does not break anyone, it waits with dignity.
2. Heroes: Murad (suitor, wants her father's blessing, flaw: pride makes him walk away), Nour (wants both love and father, flaw: cannot oppose him aloud), Hakim (father, wants to protect her, flaw: fear turns into stubbornness). Voices: Murad calm and low, Nour soft and slow on painful words, Hakim firm, short, formal.
3. Structure in 14 lines, 9 scenes: hook (lovers at dusk) / setup (the proposal) / conflict (refusal, plea, final word, Nour alone, Murad leaves, night of tears) / turn (Murad turns pain into work, Nour learns to love without hating) / resolution (father reflects, admits he may have erred, returns to Murad) / closing (reunion, question to the viewer).
4. File: `stories/scripts/firaq_bisabab_alab.script.json`. Check: `python3 vf.py write check --script ...` -> ok, one warning (the first line is a statement, not a question; the user kept it).
5. Draft with placeholder voice: `python3 vf.py produce --script ... --out-dir build/example`.
6. The crew sends notes back (line 3 is long, three solo lines in a row, exits). The writer does not change the user's words without asking; it records the notes and asks.
7. Voices: `python3 vf.py write voices` gave 14 rows. The user recorded 14 WAVs. `python3 vf.py produce --script ... --wavs t01.wav ... t14.wav --out-dir build/example_voiced` joined them, tightened pauses (93.0 s to 88.7 s) and rendered with 25 camera setups.
8. Delivered: mp4 + contact sheet, with what was and was not inspected.
