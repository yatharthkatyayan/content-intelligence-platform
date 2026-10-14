"""No-charge guard regression tests for Ryu's bounded GPU ESRGAN experiment."""
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import gpu_esrgan_trial as trial


class TrialGuardTests(unittest.TestCase):
    def test_accepts_only_capped_explicit_node_and_immutable_v5(self):
        self.assertEqual(
            ("safe-node", 30.0),
            trial.validate_args({"nodeId": "safe-node", "maxBudgetInr": 30,
                                 "maxHourlyRateInr": 37})
        )
        for args in [
            {"nodeId": "safe-node", "maxBudgetInr": 30.01},
            {"nodeId": "safe-node", "maxBudgetInr": 0},
            {"nodeId": "safe-node", "maxBudgetInr": 30, "maxHourlyRateInr": 37.01},
            {"nodeId": "../../bad", "maxBudgetInr": 30},
            {"nodeId": "safe-node", "maxBudgetInr": 30, "sourceName": "else.mp4"},
        ]:
            with self.assertRaises(ValueError):
                trial.validate_args(args)

    def test_no_gpu_launch_if_source_preparation_fails(self):
        with tempfile.TemporaryDirectory() as folder:
            state_db=Path(folder)/"state"/"test.db"
            artifact=Path(folder)/"cloud"
            api=SimpleNamespace(STATE_DB=state_db,CLOUD_ARTIFACT_ROOT=artifact)
            with patch.object(trial,"_prepare_inputs",side_effect=FileNotFoundError("missing")):
                out=trial.run_trial({"nodeId":"safe-node","maxBudgetInr":30},api)
            self.assertEqual("FAILED",out["body"]["status"])
            self.assertIsNone(out["body"]["instanceId"])
            self.assertIn("missing",out["body"]["error"])
            self.assertTrue((state_db.parent/(trial.CLOUD_JOB_ID+".json")).is_file())

    def test_dependency_free_png_preview_compares_saved_native_frames(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            (root / "inputs").mkdir()
            (root / "outputs").mkdir()
            frame=b"P6\n1080 1080\n255\n" + bytes([120, 40, 70]) * (1080*1080)
            restored=b"P6\n1080 1080\n255\n" + bytes([130, 50, 80]) * (1080*1080)
            for name in ("punch","smile"):
                (root / "inputs" / f"{name}.ppm").write_bytes(frame)
                (root / "outputs" / f"{name}.ppm").write_bytes(restored)
            previews=trial._previews(None, root)
            self.assertEqual(["punch","smile"],list(previews))
            for label in previews:
                binary=Path(previews[label]["file"]).read_bytes()
                self.assertTrue(binary.startswith(bytes.fromhex("89504e470d0a1a0a")))
                self.assertEqual((540,270),
                                 (previews[label]["width"],previews[label]["height"]))
                self.assertNotIn("base64Png", previews[label])

    def test_bounded_artifact_reader_never_invents_unretrieved_second_frame(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            cloud = root / "cloud"
            scratch = cloud / trial.CLOUD_JOB_ID
            (scratch / "inputs").mkdir(parents=True)
            (scratch / "outputs").mkdir(parents=True)
            data = b"P6\n1080 1080\n255\n" + bytes([90, 90, 110]) * (1080*1080)
            improved = b"P6\n1080 1080\n255\n" + bytes([90, 95, 110]) * (1080*1080)
            for label in ("punch", "smile"):
                (scratch / "inputs" / f"{label}.ppm").write_bytes(data)
            (scratch / "outputs" / "punch.ppm").write_bytes(improved)
            api = SimpleNamespace(CLOUD_ARTIFACT_ROOT=cloud)
            actual = trial.read_trial_artifact(api, "punch")
            self.assertEqual("VERIFIED", actual["neural"]["status"])
            self.assertLessEqual(actual["compareImageBytes"], 42000)
            self.assertEqual((180,90),
                             (actual["compareWidth"], actual["compareHeight"]))
            self.assertIn("comparePngBase64", actual)
            self.assertEqual(
                "MISSING",
                trial.read_trial_artifact(api, "smile")["neural"]["status"],
            )
            with self.assertRaises(ValueError):
                trial.read_trial_artifact(api, "../../secret")

    def test_status_does_not_return_previews_and_is_recoverable(self):
        with tempfile.TemporaryDirectory() as folder:
            state_db=Path(folder)/"state"/"test.db"
            path=state_db.parent/(trial.CLOUD_JOB_ID+".json")
            path.parent.mkdir(parents=True)
            path.write_text(json.dumps({"status":"COMPLETED","instanceId":"x",
                                         "previewsBase64":"private"}))
            info=trial.read_status(SimpleNamespace(STATE_DB=state_db))
            self.assertEqual("COMPLETED",info["status"])
            self.assertNotIn("previewsBase64",info)


if __name__ == "__main__":
    unittest.main()
