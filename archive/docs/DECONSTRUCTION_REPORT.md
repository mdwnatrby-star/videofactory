# Deconstruction of the reference video (style analysis)

Reference: a public TikTok video the user sent (https://vm.tiktok.com/ZSsAnjWy3/). It was downloaded once for analysis only. The video, frames and audio are NOT in this package.
Fetched copy: 576x1024, 30 fps, 128.6 s, H.264 + AAC, about 1.6 MB (the lowest quality TikTok serves). Caption (Moroccan Arabic): a father always says "tomorrow", even about his daughter's drawing.

## How it was checked
- Automated: ffprobe, scene-change detection, loudness (ebur128), spectrogram, subtitle-region frame differences, colour sampling.
- By eye: a contact sheet (1 frame per 4 s over the full length), six full-size frames, an 12-frame motion strip, and a 2x zoom of one figure.
- Not possible: I cannot listen to audio or watch playback, and no speech-to-text tool was available, so the dialogue was read from the burned-in subtitles, and voice acting, accents and music are not assessed. Everything under "inferred" is a judgment from stills.

## Format (measured)
- Vertical 9:16, 128 s. Only 4 hard cuts above a low threshold (about 36 s, 42 s, 70 s, 111 s). The rest is one continuous scene where props and characters enter, change and leave. Scene changes are done by clearing props and re-staging, not by cuts or transitions.
- Subtitle changes about every 2.6 s (about 50 over the video), so about 1 line of dialogue per 2.5 s.
- Loudness about -14.5 LUFS integrated, loudness range 4.8 LU, peaks at about 0 dBFS (typical for TikTok exports). The spectrogram shows continuous speech in short bursts with brief gaps and a low noise floor (quiet parts about -44 dB). No obvious music bed was visible in the spectrogram; this is inferred from the display, not from listening.

## Visual language (observed)
- Background: near-black purple, about #100818 (RGB 16,8,24), flat, no gradient, no texture.
- One ground line (thin light grey) across the frame at about 71% of the height. Characters stand on it; props sit on it or fall onto it.
- Characters: white stick figures with thick round-capped strokes, circle head, two dot eyes, a short mouth line (mouth changes with mood), jointed arms and legs. The far-side limbs are drawn dimmer grey. Adult about 26% of frame height, child about half of that. The child has a small red hair accent.
- Palette: white and light grey line art plus ONE accent, red (about #D83840 to #E83038), used for the key word, hearts, the sun, clock slice, text inside props and highlighted labels.
- Props are simple outlined icons: desk and laptop, calendars with a red word, a clock with a red slice, stacks of bricks (stand-ins for piles of work), a framed drawing, a jar, a balance scale with a laptop on one side and a heart on the other, a row of chairs, a stage board with a word, a red spotlight cone, a door, a sun.
- Small outlined label boxes (white or red text on the background colour) float above a character or prop to name what is happening ("tomorrow", "10 minutes", "the performance").
- Typography: bold geometric Arabic sans (looks like a Kufi/Cairo style). Subtitles are plain white at the bottom (about 84 to 90% of the height), one or two lines, centered, no box, no shadow. One keyword per line may be red. The end card is large centered white text with the second line in red (a question to the viewer).

## Motion language (observed from the motion strip, inferred for timing)
- Props drop in from above and land on the ground, with a small bounce. Several drop in a staggered sequence. Labels pop in.
- Characters walk in and out, sit at a desk and type (small arm movement), kneel, raise an arm, point, offer an object, slump when sad. The motion looks like keyframed puppet animation, probably with tweening between poses.
- Camera: fixed. There is no zoom or pan in the frames inspected.
- Pacing: one idea per line of dialogue, with the picture changing at about the same moment as the subtitle.

## Audio and timing (inferred)
- Voiced dialogue between characters (at least a father and a child, judging from the story), probably recorded or generated per line, then edited so each subtitle matches a sentence.
- Subtitle changes appear to follow the sentence boundaries of the voice, which fits a pipeline of: script, per-line voice, per-line timing, then scene directions.
- Sound effects, if any, were not identifiable from the spectrogram.

## What is probably generated vs programmatic (inferred, no proof)
- Figures, props, labels, subtitles: look vector-drawn and animated programmatically (or in a 2D animation tool). Flat colours and consistent strokes suggest code or a template, not generated video.
- Voices: possibly generated speech with different voices per character; cannot be confirmed.
- No sign of generated footage or photographic imagery.

## What was built from this (style, not content)
`styles/stick`: a new stick-figure dialogue style that reproduces the visual language (dark flat background, one red accent, white rounded-stroke puppets with dot faces, props that drop in, small outlined labels, plain subtitles with one red word, a closing question card). It uses an original character rig, original props drawn in code, and original sample stories. Nothing from the reference video (script, characters, scenes, audio) was copied. See archive/docs/STICK_FORMAT.md and archive/docs/AGENT_GUIDE.md.

## Limits of this reproduction
- The reference has finer pose animation (more poses, hand-held props, richer expressions). This pack has 15 poses, 15 props and simple faces. Hand/prop interaction is approximate (props sit next to hands, they are not attached).
- Placeholder voice is tones, not speech. Real dialogue needs voices supplied by the operator (see archive/docs/NOT_TRANSFERABLE.md).
- Timing is by silence gaps or manual `phrase_starts`; there is no word-level alignment, so a mouth moves with loudness, not phonemes.
