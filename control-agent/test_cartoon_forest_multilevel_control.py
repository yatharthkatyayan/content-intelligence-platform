"""Allowlist-only opt-in command for real Windows forest walk rendering."""
import unittest
import app


class CartoonForestControlTests(unittest.TestCase):
    def test_fixed_action_prevents_paths_and_overrides(self):
        name='media.multiplane-depth-travel.cartoon-forest-walk-r1.render'
        self.assertIn(name,app.MUTATING_ACTIONS)
        call=app.command_to_call(name,{})
        self.assertEqual(call.method,'POST')
        self.assertTrue(call.url.endswith(
            '/api/v1/media/multiplane-depth-travel/cartoon-forest-walk-r1/render'))
        for x in ({'output':'../pwn.mp4'}, {'sourcePath':'../not.png'},
                  {'duration':100000}, {'publish':True}):
            with self.assertRaises(ValueError):
                app.command_to_call(name,x)


if __name__=='__main__':
    unittest.main()
