"""Fixed Windows r6 control action must not accept arbitrary arguments."""
import unittest
import app


class ForestWordCameraR6ControlTests(unittest.TestCase):
    def test_fixed_command(self):
        name="media.multiplane-depth-travel.cartoon-forest-word-camera-r6.render"
        self.assertIn(name,app.MUTATING_ACTIONS)
        call=app.command_to_call(name,{})
        self.assertEqual(call.method,"POST")
        self.assertTrue(call.url.endswith(
            "/api/v1/media/multiplane-depth-travel/cartoon-forest-word-camera-r6/render"))
        for bad in ({"fps":60},{"outputName":"../../old.mp4"},
                    {"sourceUrl":"https://example.org"},{"publish":True}):
            with self.assertRaises(ValueError):
                app.command_to_call(name,bad)


if __name__=="__main__":
    unittest.main()
