# Emotional story guide (painful story, earned happy ending)

Purpose: 60 to 90 s fictional stories that move people without manipulating them. An AI does not feel; it can only apply craft. So the craft is written down, checked by `vf.py lint`, and the script goes to a human to judge BEFORE any render.

## The arc (what the lint checks)
Set in the story JSON: `"genre": "emotional"`, `"meta": {"fiction": true}`, `"arc": {"pain": i, "turn": i, "hope": i}` (0-based line indexes).
1. Pain in line 1 or 2 (the hook). No scene-setting before it. A contradiction, a number or an absence works: "sent 300 messages, got no reply".
2. Build with 3 to 5 lines of concrete detail. Escalate with a pattern (three examples, each worse), not with adjectives.
3. Peak of pain, then one short line. Do not explain it.
4. Turning point at 35 to 70 percent of the script, and it must be an ACTION or a revealed fact, never a feeling ("she walked over", "he said why he stayed silent").
5. Hope is earned: at least one small concrete step between the turn and the happy ending, and at least 5 lines of resolution. The ending echoes an image from the opening.
6. Last line: a question to the viewer (this is what produces comments).

## Specific beats generic
- Bad: "She was very sad and life was hard." Good: "She kept the bread under her coat and let the rain hit her."
- Name objects, money, months, places, hours. At least a quarter of lines should have one.
- Show a feeling through a thing or an action; name it rarely. The lint warns when many lines name feelings (sad, tears, pain).
- One pain only. No stacking illness plus poverty plus betrayal. Stacking reads as manipulation and kills trust.

## Dignity and safety rules
- Fiction only. Never claim "true story", never use a real person's name or a real event. Put "قصة من وحي الخيال" on the end card. The lint flags claims of reality and missing `meta.fiction`.
- No graphic content: no blood, violence, abuse detail, self-harm methods, drugs. Pain is emotional. The lint flags a word list; a human still decides.
- Do not exploit grief for views: no real tragedies, no children in danger as a hook, no begging for likes ("share or your mother will...").
- Characters keep their dignity. Poor does not mean pitiful; the person acts.
- No lecture at the end. One plain lesson line at most.

## Voice and Arabic tone
- Spoken, short sentences (aim under 60 characters, hard warn at 75). One idea per line.
- Fusha mubassata (simple MSA) in a calm conversational rhythm works across countries. Moroccan Darija is warmer and more believable for dialogue, but a TTS voice may mispronounce it: use Darija only in short quoted lines, and have a human check the audio. Never mix dialects inside one sentence.
- Avoid "!" ":" and guillemets in on-screen text: the Arabic font lacks those glyphs. Use the Arabic question mark and full stops.
- Quiet beats hurt more than loud ones. No exclamation stacks, no "it was the saddest day of my life".
- Avoid cliches: "the world is cruel", "tears fell like rain", "destiny", "life goes on".

## Production notes (stick style)
- Slow the pace at the peak: hold the image when needed; use camera movement on the turning action only when it clarifies the change.
- Colour: red only for the 1 or 2 key words of the whole story (e.g. "mother").
- Music optional and quiet; if used, duck under the voice. Voice quality decides everything: use a real, warm human-like voice file, not the placeholder tone.
- A human must read the script (and later hear the voice) before publishing. The checker cannot judge feeling.

## Workflow
1. Write the script as lines with a beat note per line (see stories/emotional/*.md).
2. `python3 vf.py lint --story stories/emotional/X.json --style stick`
3. Human review of the text. Fix.
4. Build independently directed visual beats using `docs/VISUAL_DIRECTION.md`; only then render.
5. Do not force a new image, red accent, or zoom onto every line. A purposeful held image can be stronger than motion.
