# Not part of this package

1. Voice generation. The original videos used a text-to-speech service to make the narration WAV. It is not included and cannot be.
   Replacement input: any narration WAV (record it, or use any TTS you have rights to). `--placeholder-voice` makes a speech-like tone for layout and timing tests only.
   Impact: scene timing follows the voice you give it. Phrase starts are estimated from silence gaps, so speak with a short pause between phrases (about 0.3 s).
   If gaps are not detected, timing falls back to spreading phrases by character count.
2. Image generation. `assets/backdrop_hall.jpg` was generated once and is shipped as a plain file. The generator is not included.
   Replacement input: any portrait photo or illustration passed as `assets.backdrop` in a story. Without it the documentary hub shot uses the shipped hall image.
3. Headline screenshot. `assets/mira_headline_screenshot.png` is a cropped screenshot of a public government news page, kept only to reproduce the sample story.
   Replace or remove it for your own stories (the documentary style draws a text headline card when no screenshot is given).
4. The original "news" style video's source code was lost before packaging. `styles/news` is a new, simpler broadcast layout written for this package. It is not a copy of the earlier video.
5. Accounts, credentials, API keys and the surrounding assistant platform are not in the package and are not needed to run it.
6. Playback and listening review. QA scripts are automated measurements. A human still needs to watch and listen.
