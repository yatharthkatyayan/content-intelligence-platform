"""Guarded control route smoke checks for fixed Lanka horizontal first layer."""
import unittest
import app


class LankaControlRouteTests(unittest.TestCase):
    def test_battle_foreground_render_route_and_rejection(self):
        action="media.multiplane-depth-travel.lanka-foreground-r1.render"
        self.assertIn(action,app.MUTATING_ACTIONS)
        call=app.command_to_call(action,{})
        self.assertEqual(call.method,"POST")
        self.assertTrue(call.url.endswith(
            "/api/v1/media/multiplane-depth-travel/lanka-foreground-r1/render"))
        with self.assertRaises(ValueError):
            app.command_to_call(action,{"outputName":"different.mp4"})
        with self.assertRaises(ValueError):
            app.command_to_call(action,{"sourcePath":"../data"})


if __name__=="__main__":
    unittest.main()
