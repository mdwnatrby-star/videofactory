"""Machine-readable map of the production crew, in pipeline order. An agent reads this (`python3 vf.py crew`) to know which unit owns what."""
CREW = {"pipeline": ["writers", "voices", "set", "continuity", "director", "camera", "render", "qa"], "units": {
  "writers": {"owns": "story, screenplay, dialogue, character voice profiles, scene purpose, end card", "module": "core/writers", "input": "script.json (schemas/script.schema.json, format vf-script/1)", "output": "story.json; voice sheet",
              "commands": ["python3 vf.py write check --script S", "python3 vf.py write compile --script S --out story.json", "python3 vf.py write voices --script S"], "doc": "docs/WRITERS_ROOM.md"},
  "voices": {"owns": "recording of each line (a person or a voice agent), one WAV per line, named by the voice sheet", "module": None, "input": "voice sheet", "output": "NN.wav per line; story.phrase_starts from the real durations"},
  "set": {"owns": "locations, light per scene, dressing in depth", "module": "core/cinema/set_dept.py", "input": "story.cinema.scenes", "output": "beat world/light/props"},
  "continuity": {"owns": "blocking sanity: spacing, facing, entrances and exits, cuts", "module": "core/cinema/continuity.py", "input": "beats.actors", "output": "fixed actors; min_separation audit"},
  "director": {"owns": "coverage plan per line", "module": "core/cinema/director.py", "input": "beats (speaker, to, intent, mood), line timing", "output": "plan"},
  "camera": {"owns": "shot size, angle, moves, cuts", "module": "core/cinema/camera.py", "input": "plan", "output": "beat.visual.camera (+cuts)", "command": "python3 vf.py cinema --story S --out D --report R", "doc": "docs/CINEMA.md"},
  "render": {"owns": "frames and mix", "command": "python3 vf.py produce --script S --out-dir D [--wavs 01.wav ...]  (check, compile, crew, render)", "doc": "docs/STICKMAN3D.md"},
  "qa": {"owns": "automated checks", "module": "qa/", "note": "automated only; playback and listening are not covered"}}}
