"""Fixed-action regression for user-authorized Windows arrow r2."""
import unittest
import app

class LankaOpaqueR2ControlTests(unittest.TestCase):
    def test_fixed_bounded_command(self):
        action="media.multiplane-depth-travel.lanka-premium-arrow-volley-r2.render"
        self.assertIn(action,app.MUTATING_ACTIONS)
        result=app.command_to_call(action,{})
        self.assertEqual(result.method,"POST")
        self.assertTrue(result.url.endswith(
            "/api/v1/media/multiplane-depth-travel/lanka-premium-arrow-volley-r2/render"))
        for arg in ({"name":"r1.mp4"},{"sourcePath":"../wrong.png"},
                    {"count":1000000},{"force":True}):
            with self.assertRaises(ValueError):
                app.command_to_call(action,arg)

if __name__=="__main__":
    unittest.main()
