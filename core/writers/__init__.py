"""Writers' room: the unit that owns story, screenplay and dialogue. It sits before the cinema crew.
  script file (agent-written JSON, schemas/script.schema.json)
    -> check.py    validate(script): structure, voices, lines, timing. Returns machine-readable issues.
    -> compile.py  compile_story(script): story.json for the renderer (phrases, cast, beats with speaker/to/mood/intent, cinema.scenes)
    -> voices.py   voice_sheet(script): the numbered per-line recording list (speaker, voice profile, delivery, text, target file name)
  then core/cinema (set, continuity, director, camera) films it.
Rule based. The module does not write the story: an AI agent writes the script JSON, this unit refuses a bad script with exact reasons and
turns a good one into the story format. Contract and examples: docs/WRITERS_ROOM.md."""
from . import check, compile as compile_, voices
validate = check.validate
compile_story = compile_.compile_story
voice_sheet = voices.voice_sheet
