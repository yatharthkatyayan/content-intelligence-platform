"""Original owner-forest cutout source extraction has only fixed controls."""
import unittest
import app


class SourceLeftTreeTests(unittest.TestCase):
    def test_extract_no_caller_source_replacement(self):
        action="media.forest-v2-reference.frame-zero-extract-left-tree"
        self.assertIn(action,app.MUTATING_ACTIONS)
        self.assertEqual(app.command_to_call(action,{}).method,"POST")
        for arg in ({"source":"new.png"},{"treeSize":2},{"path":"C:/other"},{"approved":True}):
            with self.assertRaises(ValueError):
                app.command_to_call(action,arg)

    def test_inspect_read_only_and_static(self):
        action="media.forest-v2-reference.frame-zero-inspect-left-tree"
        self.assertNotIn(action,app.MUTATING_ACTIONS)
        self.assertEqual(app.command_to_call(action,{}).method,"GET")
        with self.assertRaises(ValueError):
            app.command_to_call(action,{"label":"other"})


if __name__=="__main__":
    unittest.main()
