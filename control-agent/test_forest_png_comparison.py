"""Forest owner Downloads source bridge is bounded and opt-in."""
import unittest
import app

class ForestPngControlTests(unittest.TestCase):
    def test_readonly_discovery_and_status(self):
        for suffix in ("inventory","discover","status"):
            c=app.command_to_call("media.forest-png-source."+suffix,{})
            self.assertEqual(c.method,"GET")
            self.assertTrue(c.url.endswith("/forest-approach-b-png-v1/"+suffix))
    def test_install_and_compare_are_no_argument(self):
        for action,ending in (
            ("media.forest-png-source.install","/forest-approach-b-png-v1/install"),
            ("media.forest-png-compare.render","/forest-png-svg-compare-v1/render"),
        ):
            self.assertIn(action,app.MUTATING_ACTIONS)
            c=app.command_to_call(action,{})
            self.assertEqual(c.method,"POST")
            self.assertTrue(c.url.endswith(ending))
            for payload in ({"path":"../private"},{"overwrite":True},{"sourceUrl":"https://bad.test"}):
                with self.assertRaises(ValueError):app.command_to_call(action,payload)
    def test_independent_inspection(self):
        for variant in ("png","svg"):
            c=app.command_to_call("media.forest-png-compare.inspect-"+variant,{})
            self.assertEqual(c.method,"GET")
            self.assertTrue(c.url.endswith("/forest-png-svg-compare-v1/inspect/"+variant))

if __name__=="__main__":unittest.main()
