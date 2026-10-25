"""Guarded r8 Windows local forest action."""
import unittest
import app


class R8ControlTests(unittest.TestCase):
    def test_allowlist(self):
        action="media.multiplane-depth-travel.cartoon-forest-reference-leg-gap-r8.render"
        self.assertIn(action,app.MUTATING_ACTIONS)
        route=app.command_to_call(action,{})
        self.assertEqual(route.method,"POST")
        self.assertTrue(route.url.endswith("/api/v1/media/multiplane-depth-travel/cartoon-forest-reference-leg-gap-r8/render"))
        for bad in ({"outputName":"r7.mp4"},{"fps":120},{"publish":True}):
            with self.assertRaises(ValueError):
                app.command_to_call(action,bad)


if __name__=="__main__":
    unittest.main()
