"""V2 forest cutouts keep the same immutable scene and use fixed action routing."""
import unittest
import app

class ForestRegistrationControlTests(unittest.TestCase):
    def test_no_argument_mutating_render(self):
        action="media.forest-png-compare-v2.render"
        self.assertIn(action,app.MUTATING_ACTIONS)
        call=app.command_to_call(action,{})
        self.assertEqual(call.method,"POST")
        self.assertTrue(call.url.endswith("/forest-png-svg-compare-v2/render"))
        with self.assertRaises(ValueError):
            app.command_to_call(action,{"path":"../unsafe.png"})

    def test_readonly_inspections(self):
        for variant in ("png","svg"):
            call=app.command_to_call("media.forest-png-compare-v2.inspect-"+variant,{})
            self.assertEqual(call.method,"GET")
            self.assertTrue(call.url.endswith("/forest-png-svg-compare-v2/inspect/"+variant))
            with self.assertRaises(ValueError):
                app.command_to_call("media.forest-png-compare-v2.inspect-"+variant,{"overwrite":True})

if __name__=="__main__":
    unittest.main()
