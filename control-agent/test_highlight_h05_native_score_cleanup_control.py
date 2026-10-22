"""Exactly one immutable original H05 r2 score-cleanup control: no input paths."""
import unittest
import app


class H05ScoreCleanupControlTests(unittest.TestCase):
    def test_scoped_mutating_action_with_no_user_args(self):
        action = "media.highlight-h05-original-r2-native-score-quiet-gap-cleanup"
        self.assertIn(action, app.MUTATING_ACTIONS)
        self.assertNotIn(action, app.NEXT_SHORT_START_GUARDED_ACTIONS)
        call = app.command_to_call(action, {})
        self.assertEqual(call.method, "POST")
        self.assertTrue(call.url.endswith(
            "/api/v1/media/highlight/h05-original-r2-native-score-quiet-gap-cleanup"
        ))
        self.assertFalse(call.body)
        with self.assertRaisesRegex(ValueError, "no arguments"):
            app.command_to_call(action, {"sourceFile": "another-video.mp4"})
        with self.assertRaisesRegex(ValueError, "no arguments"):
            app.command_to_call(action, {"music": "roomlost"})


if __name__ == "__main__":
    unittest.main()
