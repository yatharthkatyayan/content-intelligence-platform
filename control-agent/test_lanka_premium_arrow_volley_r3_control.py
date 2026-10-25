"""Regression for r3 no-args Windows media renderer action."""
import unittest
import app

class R3RouteTests(unittest.TestCase):
    def test_approved_route_exists_and_no_arbitrary_args(self):
        name="media.multiplane-depth-travel.lanka-premium-arrow-volley-r3.render"
        self.assertIn(name,app.MUTATING_ACTIONS)
        call=app.command_to_call(name,{})
        self.assertEqual(call.method,"POST")
        self.assertTrue(call.url.endswith("/api/v1/media/multiplane-depth-travel/lanka-premium-arrow-volley-r3/render"))
        with self.assertRaises(ValueError):
            app.command_to_call(name,{"sourcePath":"../wrong.png"})

if __name__=="__main__":
    unittest.main()
