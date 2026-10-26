"""Bounded GitHub issue-driven forest calibration actions."""
import unittest
import app


class ForestReferenceControlTests(unittest.TestCase):
    def test_calibration_is_guarded_no_argument_mutation(self):
        a="media.forest-v2-reference.calibrate"
        self.assertIn(a,app.MUTATING_ACTIONS)
        req=app.command_to_call(a,{})
        self.assertEqual(req.method,"POST")
        self.assertTrue(req.url.endswith("/forest-approach-b-v2/reference-calibrate"))
        for unsafe in ({"path":"C:\\Users\\x.png"},{"shift":[1,10]},{"approved":True},
                       {"overwrite":True}):
            with self.assertRaises(ValueError):
                app.command_to_call(a,unsafe)

    def test_geometric_fit_only_creates_unapproved_candidate(self):
        a="media.forest-v2-reference.fit-candidate"
        self.assertIn(a, app.MUTATING_ACTIONS)
        r=app.command_to_call(a,{})
        self.assertEqual(r.method,"POST")
        self.assertTrue(r.url.endswith("/reference-fit-candidate"))
        for bad in ({"dx":22},{"approved":True},{"path":"../source.png"}):
            with self.assertRaises(ValueError):
                app.command_to_call(a,bad)
        for label in ("fit-candidate","fit-half-blend"):
            view=app.command_to_call("media.forest-v2-reference.inspect-"+label,{})
            self.assertEqual(view.method,"GET")
            self.assertTrue(view.url.endswith("/reference-fit-inspect/"+label))

    def test_reference_object_crops_require_authorized_instance_id(self):
        action="media.forest-v2-reference.inspect-object"
        call=app.command_to_call(action,{"objectId":"walking_boy"})
        self.assertEqual(call.method,"GET")
        self.assertTrue(call.url.endswith("/reference-object-inspect/walking_boy"))
        for invalid in ({},{"objectId":"../../etc/passwd"},{"objectId":"walking_boy","path":"x"},
                        {"objectId":"does_not_exist"},{"objectId":2}):
            with self.assertRaises(ValueError):
                app.command_to_call(action,invalid)

    def test_discover_status_replay_are_read_only(self):
        for suffix in ("discover","status","replay-verify"):
            r=app.command_to_call("media.forest-v2-reference."+suffix,{})
            self.assertEqual(r.method,"GET")
            self.assertTrue(r.url.endswith("/reference-"+suffix))

    def test_fixed_reference_previews_are_no_argument(self):
        for label in ("reference","projected","reference-vs-projected","half-blend","difference-3x"):
            action="media.forest-v2-reference.inspect-"+label
            r=app.command_to_call(action,{})
            self.assertEqual(r.method,"GET")
            self.assertTrue(r.url.endswith("/reference-inspect/"+label))
            with self.assertRaises(ValueError):
                app.command_to_call(action,{"path":"outside"})


if __name__=="__main__":
    unittest.main()
