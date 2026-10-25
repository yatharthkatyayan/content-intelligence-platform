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
        r2="media.multiplane-depth-travel.lanka-foreground-r2.render"
        self.assertIn(r2,app.MUTATING_ACTIONS)
        self.assertTrue(app.command_to_call(r2,{}).url.endswith(
            "/api/v1/media/multiplane-depth-travel/lanka-foreground-r2/render"))
        with self.assertRaises(ValueError):
            app.command_to_call(r2,{"revision":"r1"})


if __name__=="__main__":
    unittest.main()
