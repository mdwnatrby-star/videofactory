import copy, json, os, sys, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from core import writers, cinema, validate
PATH = os.path.join(ROOT, "stories", "scripts", "firaq_bisabab_alab.script.json")

def load():
    with open(PATH, encoding="utf-8") as f: return json.load(f)

class WritersRoom(unittest.TestCase):
    def test_example_script_is_clean(self):
        self.assertEqual(writers.check.errors(writers.validate(load())), [])

    def test_compiles_and_feeds_the_cinema_crew(self):
        st = writers.compile_story(load()); self.assertEqual(validate.check(st, "stickman3d"), [])
        d, rep = cinema.direct(st); self.assertGreaterEqual(rep["min_separation_m"], 1.1); self.assertEqual(validate.check(d, "stickman3d"), [])
        self.assertEqual(len(st["phrases"]), 14); self.assertEqual(st["beats"][-1]["big"][-1]["text"], "أم تهدم؟")

    def test_compiled_story_matches_the_hand_built_one(self):
        old = json.load(open(os.path.join(ROOT, "stories", "philosophy", "firaq_bisabab_alab.json"), encoding="utf-8"))
        st = writers.compile_story(load())
        self.assertEqual(st["phrases"], old["phrases"]); self.assertEqual(st["cinema"], old["cinema"]); self.assertEqual(st["arc"], old["arc"])

    def test_bad_scripts_are_refused_with_paths(self):
        s = load(); s["scenes"][1]["lines"][0]["speaker"] = "ghost"; s["scenes"][0]["lines"][0]["text"] = "x" * 120; del s["characters"]["nour"]["voice"]["style"]
        codes = {(i["code"], i["path"]) for i in writers.check.errors(writers.validate(s))}
        self.assertIn(("speaker", "scenes[1].lines[0].speaker"), codes); self.assertIn(("length", "scenes[0].lines[0].text"), codes); self.assertIn(("voice", "characters.nour.voice.style"), codes)
        with self.assertRaises(ValueError): writers.compile_story(s)

    def test_speaker_must_be_in_scene_and_structure_required(self):
        s = load(); s["scenes"][0]["role"] = "setup"
        self.assertTrue(any(i["code"] == "structure" for i in writers.validate(s)))
        s = load(); s["scenes"][0]["characters"] = ["murad"]
        self.assertTrue(any(i["code"] in ("speaker_scene", "staging") for i in writers.validate(s)))

    def test_voice_sheet_is_ordered_and_complete(self):
        rows = writers.voice_sheet(load()); self.assertEqual([r["n"] for r in rows], list(range(1, 15))); self.assertEqual(rows[0]["file"], "01.wav")
        self.assertTrue(all(r["voice"]["style"] and r["text"] for r in rows))

    def test_crew_map_lists_every_unit(self):
        from core import crew; self.assertEqual(set(crew.CREW["pipeline"]) - set(crew.CREW["units"]), {"render", "qa"} - set(crew.CREW["units"]))
        for u in ("writers", "set", "continuity", "director", "camera"): self.assertIn(u, crew.CREW["units"])

if __name__ == "__main__": unittest.main()

class CrewLoop(unittest.TestCase):
    def test_showrunner_estimates_and_reports(self):
        from core import showrunner
        r = showrunner.run(load(), None, (45, 120)); self.assertIn(r["status"], ("ready", "needs_revision")); self.assertEqual(r["timing_source"], "estimate (no recorded voices)")

    def test_producer_tightens_pauses_only_and_flags_too_long(self):
        from core import showrunner
        durs = [7.0] * 14
        r = showrunner.run(load(), durs, (60, 90)); self.assertTrue(r["applied"]); self.assertFalse(r["applied"][0]["words_changed"])
        self.assertEqual(r["status"], "needs_revision"); self.assertTrue(any(n["code"] == "too_long" and n["from"] == "producer" for n in r["notes"]))

    def test_real_durations_fit_after_tightening(self):
        from core import showrunner
        durs = [3.13, 5.12, 9.45, 3.75, 5.02, 6.03, 6.49, 6.15, 7.96, 3.85, 7.73, 6.1, 6.34, 6.12]
        r = showrunner.run(load(), durs, (60, 90)); self.assertEqual(r["status"], "ready"); self.assertLessEqual(r["length"], 90); self.assertLess(r["length"], r["length_before"])

    def test_crew_sends_notes_back_to_writers(self):
        d, rep = cinema.direct(writers.compile_story(load())); codes = {n["code"] for n in rep["crew_notes"]}
        self.assertIn("exit_added", codes); self.assertIn("kept_in_scene", codes); self.assertTrue(all(n["to"] == "writers" for n in rep["crew_notes"]))

    def test_writer_hint_reaches_the_director(self):
        s = load(); s["scenes"][1]["lines"][0]["coverage"] = "master"
        st = writers.compile_story(s); self.assertEqual(st["beats"][1]["coverage"], "master")
        d, rep = cinema.direct(st); self.assertEqual(rep["plan"][1]["hint"], "master")

    def test_hint_without_listener_comes_back_as_a_note(self):
        s = load(); s["scenes"][3]["lines"][0]["coverage"] = "ots"
        d, rep = cinema.direct(writers.compile_story(s)); self.assertTrue(any(n["code"] == "hint_ignored" for n in rep["crew_notes"]))

    def test_assemble_joins_lines(self):
        import tempfile, wave
        from core import voices_assemble as VA
        d = tempfile.mkdtemp(); ps = []
        for i in range(3):
            p = f"{d}/{i}.wav"; w = wave.open(p, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000); w.writeframes(b"\1\0" * 8000); w.close(); ps.append(p)
        r = VA.assemble(ps, f"{d}/o.wav", .5, .2, 1.0); self.assertEqual(r["phrase_starts"][0], 0); self.assertAlmostEqual(r["total_seconds"], .2 + 3 + 1.0 + 1.0, 1)
