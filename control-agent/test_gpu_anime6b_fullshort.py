"""Offline, no-credit budget/source/stop guard tests for full-square Anime 6B."""
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import gpu_anime6b_fullshort as m

NODE="d321e692-3fec-42d0-b684-81ea39bdb84b"

class FullShortSafetyTests(unittest.TestCase):
    def test_rate_total_budget_source_node(self):
        self.assertEqual((NODE,25.),m.validate({"nodeId":NODE,"maxBudgetInr":25,
                                               "maxHourlyRateInr":37}))
        for bad in [
            {"nodeId":NODE,"maxBudgetInr":25.1},
            {"nodeId":NODE,"maxBudgetInr":0},
            {"nodeId":NODE,"maxBudgetInr":25,"maxHourlyRateInr":37.1},
            {"nodeId":"../../shell","maxBudgetInr":20},
            {"nodeId":NODE,"maxBudgetInr":25,"sourceName":"source.mp4"},
        ]:
            with self.assertRaises(ValueError):m.validate(bad)

    def test_no_cloud_gpu_started_without_exact_immutable_video(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            api=SimpleNamespace(STATE_DB=root/"state"/"a.db",
                                CLOUD_ARTIFACT_ROOT=root/"cloud")
            result=m.trial({"nodeId":NODE,"maxBudgetInr":25},api)["body"]
            self.assertEqual("FAILED",result["status"])
            self.assertIsNone(result["instanceId"])
            self.assertTrue(result["stopVerified"] is False)
            self.assertTrue((api.STATE_DB.parent/m.STATE_NAME).exists())

    def test_duplicate_paid_run_cannot_erase_prior_job(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            f=root/"state"/m.STATE_NAME
            f.parent.mkdir(parents=True)
            f.write_text(json.dumps({"status":"FAILED","instanceId":"node",
                                     "stopVerified":False}))
            api=SimpleNamespace(STATE_DB=root/"state"/"a.db")
            with self.assertRaises(RuntimeError):
                m.trial({"nodeId":NODE,"maxBudgetInr":20},api)
            self.assertEqual("FAILED",m.status(api)["status"])

if __name__=="__main__":
    unittest.main()
