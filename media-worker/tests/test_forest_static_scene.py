"""Static forest preview is read-only except fixed no-args render and is not video."""
import unittest
from unittest.mock import patch
from app import forest_static_scene as f

class ForestStaticWorkerTests(unittest.TestCase):
    def test_only_fixed_local_endpoint_allowed(self):
        with self.assertRaises(RuntimeError): f._worker_call("POST","/../../etc")
        with self.assertRaises(RuntimeError): f._worker_call("PUT","/render")

if __name__=="__main__":
    unittest.main()
