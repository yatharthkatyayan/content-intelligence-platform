"""H05 original r2 hard mute when no dialogue: strict no-argument action."""
import unittest
import app


class H05DialogueOnlyControlTests(unittest.TestCase):
    def test_bounded_no_argument_original_master_post(self):
        action = "media.highlight-h05-original-r2-dialogue-only-review"
        self.assertIn(action, app.MUTATING_ACTIONS)
        self.assertNotIn(action, app.NEXT_SHORT_START_GUARDED_ACTIONS)
        call = app.command_to_call(action, {})
        self.assertEqual(call.method, "POST")
        self.assertTrue(call.url.endswith(
            "/api/v1/media/highlight/h05-original-r2-dialogue-only-review"
        ))
        self.assertFalse(call.body)
        for args in ({"outputFile": "x.mp4"}, {"sourceFile": "phonk.mp4"},
                     {"newMusic": "roomlost"}):
            with self.assertRaisesRegex(ValueError, "no arguments"):
                app.command_to_call(action, args)


if __name__ == "__main__":
    unittest.main()
