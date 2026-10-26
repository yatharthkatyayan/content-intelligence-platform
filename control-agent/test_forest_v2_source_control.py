"""Verify new V2 forest media-source actions are bounded and immutable."""
import unittest
import app


class V2ScenicSourceControlTests(unittest.TestCase):
    def test_exact_fixed_source_actions(self):
        for action in ("media.forest-v2-source.discover",
                       "media.forest-v2-source.status",
                       "media.forest-v2-source.install"):
            call = app.command_to_call(action, {})
            self.assertEqual(call.method, "POST" if action.endswith("install") else "GET")
            self.assertIn("/api/v1/media/forest-approach-b-v2/source-", call.url)
            for args in ({"path": "../Downloads"}, {"overwrite": True},
                         {"url": "https://example.com"}, {"source": "/tmp/x"}):
                with self.assertRaises(ValueError):
                    app.command_to_call(action, args)

    def test_install_is_mutating(self):
        self.assertIn("media.forest-v2-source.install", app.MUTATING_ACTIONS)


if __name__ == "__main__":
    unittest.main()
