import unittest, os, sys, io
try:
    import cairo, PIL  # modern_stickman needs pycairo + Pillow (optional, see modern_stickman/requirements.txt); skip these tests where they are not installed
except ImportError:
    raise unittest.SkipTest("pycairo/Pillow not installed")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "modern_stickman"))
import places
class T(unittest.TestCase):
    def test_presets_render_day_and_night(self):
        for n in places.PRESETS:
            for tm in ("day", "night"):
                s = places.render(places.spec(n, time=tm), 0.5, 320, 180, 160); self.assertEqual(s.get_width(), 320)
    def test_same_spec_same_picture(self):
        a = places.render(places.spec("street", seed=3), 0, 320, 180, 160).get_data(); b = places.render(places.spec("street", seed=3), 0, 320, 180, 160).get_data(); self.assertEqual(bytes(a), bytes(b))
    def test_seed_changes_layout(self):
        a = places.render(places.spec("street", seed=3), 0, 320, 180, 160).get_data(); b = places.render(places.spec("street", seed=4), 0, 320, 180, 160).get_data(); self.assertNotEqual(bytes(a), bytes(b))
    def test_custom_place_and_weather(self):
        sp = places.spec("custom", indoor=True, wall="#223344", floor="carpet", windows=2, furniture=["bed", "lamp"], time="dusk", weather="rain")
        self.assertEqual(places.validate(sp), []); places.render(sp, 1.0, 320, 180, 160)
    def test_bad_values_rejected(self):
        self.assertTrue(places.validate(places.spec("street", time="noon"))); self.assertTrue(places.validate({"place": "moon"})); self.assertTrue(places.validate(places.spec("room", furniture=["piano"])))
        with self.assertRaises(ValueError): places.render({"place": "moon"}, 0, 320, 180, 160)
    def test_transition(self):
        a = places.render(places.spec("room"), 0, 320, 180, 160); b = places.render(places.spec("park", time="night"), 0, 320, 180, 160)
        for m in ("fade", "slide"): self.assertEqual(places.blend(a, b, 0.5, m, 320, 180).get_width(), 320)
if __name__ == "__main__": unittest.main()
