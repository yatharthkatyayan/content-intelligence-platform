"""Control only allows an opt-in immutable forest still and read-only inspection."""
import unittest
import app

class ForestStaticSceneControlTests(unittest.TestCase):
    def test_static_preview_action(self):
        name="media.forest-static-scene.render"
        self.assertIn(name,app.MUTATING_ACTIONS)
        c=app.command_to_call(name,{})
        self.assertEqual(c.method,"POST")
        self.assertTrue(c.url.endswith("/api/v1/media/scene-packs/forest-approach-b-static-v1/render"))
        for bad in ({"source":"x"},{"name":"../../forest.svg"},{"camera":{"z":1}}):
            with self.assertRaises(ValueError):app.command_to_call(name,bad)
    def test_readonly_inspect(self):
        c=app.command_to_call("media.forest-static-scene.inspect",{})
        self.assertEqual(c.method,"GET")
        self.assertTrue(c.url.endswith("/api/v1/media/scene-packs/forest-approach-b-static-v1/inspect"))

if __name__=="__main__":
    unittest.main()
