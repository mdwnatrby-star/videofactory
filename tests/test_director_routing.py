import unittest
from core.director import resolve_style

class DirectorRoutingTests(unittest.TestCase):
    def test_modes_route_to_distinct_visual_languages(self):
        cases={"character_narrative":"stickman3d","stickman_story":"stickman3d","legacy_stick_2d":"stick","cinematic_documentary":"documentary","data_explainer":"infographic","news_analysis":"news","spatial_explainer":"spatial3d","product_visualization":"spatial3d","abstract_visual":"spatial3d"}
        for mode,style in cases.items():
            with self.subTest(mode=mode):
                self.assertEqual(resolve_style({"director":{"content_mode":mode}},"auto"),style)
    def test_explicit_visual_language_overrides_mode(self):
        story={"director":{"content_mode":"character_narrative","visual_language":"spatial3d"}}
        self.assertEqual(resolve_style(story,"auto"),"spatial3d")
    def test_auto_does_not_guess_from_words(self):
        with self.assertRaisesRegex(ValueError,"will not guess"):
            resolve_style({"phrases":["A planet is beautiful"]},"auto")
    def test_spatial_scene_type_is_unambiguous(self):
        self.assertEqual(resolve_style({"scenes":[{"type":"spatial3d"}]},"auto"),"spatial3d")

if __name__=="__main__":
    unittest.main()
