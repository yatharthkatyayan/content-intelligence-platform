"""Visual-fit endpoints forbid arbitrary paths, poses and silent promotion."""
import unittest
import app


class ForestVisualFitControlTests(unittest.TestCase):
    def test_fixed_non_destructive_generator(self):
        action = "media.forest-v2-reference.visual-fit-propose"
        self.assertIn(action, app.MUTATING_ACTIONS)
        c = app.command_to_call(action, {})
        self.assertEqual(c.method, "POST")
        self.assertTrue(c.url.endswith("/visual-fit-propose"))
        for unsafe in ({"dx": -30}, {"filePath": "../foo"}, {"approved": True}, {"variant": "custom"}):
            with self.assertRaises(ValueError):
                app.command_to_call(action, unsafe)

    def test_replay_is_read_only(self):
        action = "media.forest-v2-reference.visual-fit-replay-verify"
        c = app.command_to_call(action, {})
        self.assertEqual(c.method, "GET")
        self.assertTrue(c.url.endswith("/visual-fit-replay-verify"))
        self.assertNotIn(action, app.MUTATING_ACTIONS)
        with self.assertRaises(ValueError):
            app.command_to_call(action, {"override": True})

    def test_preview_must_be_named_preset(self):
        action = "media.forest-v2-reference.inspect-visual-fit"
        for variant in ("tree-gentle", "tree-wide", "tree-rock"):
            c = app.command_to_call(action, {"variant": variant})
            self.assertEqual(c.method, "GET")
            self.assertTrue(c.url.endswith("/visual-fit-inspect/"+variant))
        for data in ({}, {"variant": "../"}, {"variant": "tree-wide", "path": "x"}, {"variant": 2}):
            with self.assertRaises(ValueError):
                app.command_to_call(action, data)


if __name__ == "__main__":
    unittest.main()
