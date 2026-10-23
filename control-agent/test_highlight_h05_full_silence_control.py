"""Fully-silent original H05 r2 action is allowlisted and refuses all inputs."""
import unittest
import app


class FullySilentH05ControlTests(unittest.TestCase):
    def test_zero_arg_mutating_control_action(self):
        action = "media.highlight-h05-original-r2-fully-silent-review"
        self.assertIn(action, app.MUTATING_ACTIONS)
        self.assertNotIn(action, app.NEXT_SHORT_START_GUARDED_ACTIONS)
        call = app.command_to_call(action, {})
        self.assertEqual(call.method, "POST")
        self.assertTrue(call.url.endswith(
            "/api/v1/media/highlight/h05-original-r2-fully-silent-review"
        ))
        self.assertFalse(call.body)
        for args in (
            {"sourceFile": "music-test.mp4"},
            {"outputName": "overwrite-original.mp4"},
            {"retainDialogue": True},
        ):
            with self.assertRaisesRegex(ValueError, "no arguments"):
                app.command_to_call(action, args)


if __name__ == "__main__":
    unittest.main()
