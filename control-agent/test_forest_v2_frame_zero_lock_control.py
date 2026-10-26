"""No arbitrary scene coords, source paths or camera work in frame-zero action."""
import unittest
import app


class FrameZeroControlTests(unittest.TestCase):
    def test_step_is_guarded_no_argument_mutation(self):
        action="media.forest-v2-reference.frame-zero-next"
        self.assertIn(action,app.MUTATING_ACTIONS)
        r=app.command_to_call(action,{})
        self.assertEqual(r.method,"POST")
        self.assertTrue(r.url.endswith("/frame-zero-next-layer"))
        for data in ({"camera":0},{"path":"C:/temp"},{"frame":999},{"approved":True}):
            with self.assertRaises(ValueError):
                app.command_to_call(action,data)

    def test_source_comparison_inspect_only_named_index_and_mode(self):
        action="media.forest-v2-reference.frame-zero-inspect"
        for i in (0,4,12):
            for mode in ("full","crop"):
                c=app.command_to_call(action,{"step":i,"mode":mode})
                self.assertEqual(c.method,"GET")
                self.assertTrue(c.url.endswith(f"/frame-zero-inspect/{i}/{mode}"))
        for args in ({"step":0},{"step":13,"mode":"full"},
                     {"step":"0","mode":"full"},{"step":0,"mode":"../../"},
                     {"step":True,"mode":"full"},{"step":0,"mode":"crop","path":"other"}):
            with self.assertRaises(ValueError):
                app.command_to_call(action,args)

    def test_replay_read_only(self):
        action="media.forest-v2-reference.frame-zero-replay-verify"
        self.assertNotIn(action,app.MUTATING_ACTIONS)
        self.assertEqual(app.command_to_call(action,{}).method,"GET")
        with self.assertRaises(ValueError):
            app.command_to_call(action,{"shiftX":1})


if __name__=="__main__":
    unittest.main()
