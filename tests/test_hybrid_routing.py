import unittest
from core.director import resolve_scene_styles, resolve_style
from core.validate import check

class HybridRoutingTests(unittest.TestCase):
    def sample(self):
        return {"phrases":["Opening","3D scene","Closing"],"director":{"content_mode":"data_explainer"},"scenes":[
            {"type":"hook","from":0,"title":"Start","visual_language":"infographic"},
            {"type":"spatial3d","from":1,"world":"void","visual_language":"spatial3d"},
            {"type":"cta","from":2,"question":"Done?","button":"End","visual_language":"news"}]}

    def test_per_scene_overrides_project_fallback(self):
        story=self.sample()
        fallback,plan=resolve_scene_styles(story,"auto")
        self.assertEqual(fallback,"infographic")
        self.assertEqual(plan,["infographic","spatial3d","news"])
        self.assertEqual(resolve_style(story,"auto"),"infographic")

    def test_hybrid_validation_accepts_multiple_scene_families(self):
        self.assertEqual(check(self.sample(),"hybrid"),[])

    def test_hybrid_rejects_unknown_visual_language(self):
        story=self.sample()
        story["scenes"][1]["visual_language"]="blender"
        self.assertTrue(any("visual_language" in e for e in check(story,"hybrid")))

    def test_auto_accepts_complete_explicit_plan_without_project_mode(self):
        story=self.sample()
        story.pop("director")
        fallback,plan=resolve_scene_styles(story,"auto")
        self.assertEqual(plan,["infographic","spatial3d","news"])
        self.assertIn(fallback,set(plan))

if __name__=="__main__":
    unittest.main()
