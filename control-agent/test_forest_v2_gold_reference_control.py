"""Pinned gold-tree extraction accepts no user-supplied source paths or edits."""
import unittest
import app


class SourceFaithfulGoldActionTests(unittest.TestCase):
    def test_generator_guarded_and_immutable(self):
        action="media.forest-v2-reference.gold-candidate"
        self.assertIn(action,app.MUTATING_ACTIONS)
        result=app.command_to_call(action,{})
        self.assertEqual(result.method,"POST")
        self.assertTrue(result.url.endswith("/gold-reference-candidate"))
        for bad in ({"path":"D:\\Downloads"},{"overwrite":True},
                    {"mode":"replace"},{"approved":True},
                    {"sourceUrl":"https://example.com"}):
            with self.assertRaises(ValueError):
                app.command_to_call(action,bad)

    def test_replay_requires_frozen_scene_no_mutation(self):
        action="media.forest-v2-reference.gold-replay-verify"
        r=app.command_to_call(action,{})
        self.assertEqual(r.method,"GET")
        self.assertTrue(r.url.endswith("/gold-reference-replay-verify"))
        for bad in ({"path":"other"},{"adjust":[2,3]},{"approved":True},
                    {"replaceOld":True}):
            with self.assertRaises(ValueError):
                app.command_to_call(action,bad)

    def test_inspection_only_accepts_fixed_preview_labels(self):
        for name in ("candidate","half-blend"):
            action="media.forest-v2-reference.inspect-gold-"+name
            call=app.command_to_call(action,{})
            self.assertEqual(call.method,"GET")
            self.assertTrue(call.url.endswith("/gold-reference-inspect/"+name))
            with self.assertRaises(ValueError):
                app.command_to_call(action,{"src":"any"})


if __name__=="__main__":
    unittest.main()
