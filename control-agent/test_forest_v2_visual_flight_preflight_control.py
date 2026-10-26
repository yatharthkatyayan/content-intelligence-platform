"""Guarded still-only camera tests cannot overwrite original scene or final video."""
import unittest
import app


class VisualFlightQAControlTests(unittest.TestCase):
    def test_render_does_not_accept_user_camera_parameters(self):
        action="media.forest-v2-reference.visual-fit-camera-qa"
        self.assertIn(action, app.MUTATING_ACTIONS)
        call=app.command_to_call(action,{})
        self.assertEqual(call.method,"POST")
        self.assertTrue(call.url.endswith("/visual-fit-camera-qa"))
        for bad in ({"cameraZ": 99}, {"path": "output.mp4"}, {"approved": True}):
            with self.assertRaises(ValueError):
                app.command_to_call(action,bad)

    def test_replay_is_read_only(self):
        action="media.forest-v2-reference.visual-fit-camera-replay-verify"
        call=app.command_to_call(action,{})
        self.assertEqual(call.method,"GET")
        self.assertNotIn(action,app.MUTATING_ACTIONS)
        with self.assertRaises(ValueError):
            app.command_to_call(action,{"force": True})

    def test_pinned_camera_inspection(self):
        action="media.forest-v2-reference.inspect-visual-fit-camera"
        for label in ("opening", "near", "middle", "late"):
            call=app.command_to_call(action,{"label":label})
            self.assertEqual(call.method,"GET")
            self.assertTrue(call.url.endswith("/visual-fit-camera-inspect/"+label))
        for bad in ({}, {"label": "other"}, {"label":"near","path":"X"}):
            with self.assertRaises(ValueError):
                app.command_to_call(action,bad)


if __name__ == "__main__":
    unittest.main()
