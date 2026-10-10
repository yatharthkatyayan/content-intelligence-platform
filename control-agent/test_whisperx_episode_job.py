import tempfile
import time
import unittest
from pathlib import Path

from test_whisperx_recovery import FakeRequests, args
from whisperx_episode_job import job_status, pause_episode, start_episode


class LocalWhisperxWholeEpisodeTest(unittest.TestCase):

    def _terminal(self, request_args, root, timeout_seconds=3):
        until = time.monotonic() + timeout_seconds
        while time.monotonic() < until:
            result = job_status(request_args, root)
            if not result["active"] and result["status"] not in (
                "RUNNING", "QUEUED", "INTERRUPTED_RESUMABLE"
            ):
                return result
            time.sleep(0.01)
        self.fail("local test whole-episode job did not complete")

    def test_one_start_runs_whole_episode_then_imports_to_spring(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            fake = FakeRequests()
            request = args(0, 21, 21)
            started = start_episode(
                request, root, "http://worker", "http://spring", fake
            )
            self.assertEqual("STARTED", started["status"])
            final = self._terminal(request, root)
            self.assertEqual("TRANSCRIPT_IMPORTED_NEEDS_TWO_PASS_REVIEW",
                             final["status"])
            self.assertTrue(final["coverage"]["readyForImport"])
            self.assertEqual(1, fake.window_calls)
            self.assertEqual(1, len(fake.imports))
            self.assertEqual("WHISPER_X", fake.imports[0]["engine"])
            self.assertEqual("medium.en", fake.imports[0]["model"])
            self.assertEqual(
                "TRANSCRIPT_IMPORTED_NEEDS_TWO_PASS_REVIEW",
                start_episode(request, root, "http://worker",
                              "http://spring", fake)["status"],
            )
            self.assertEqual(1, fake.window_calls)

    def test_resumes_from_existing_windows_no_retranscription(self):
        from whisperx_recovery import recover_window
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            fake = FakeRequests()
            request = args(0, 12, 21)
            recover_window(request, root, "http://worker", fake)
            fake.window_calls = 0
            started = start_episode(
                request, root, "http://worker", "http://spring", fake
            )
            self.assertEqual("STARTED", started["status"])
            final = self._terminal(request, root)
            self.assertEqual("TRANSCRIPT_IMPORTED_NEEDS_TWO_PASS_REVIEW",
                             final["status"])
            self.assertEqual(1, fake.window_calls)
            self.assertEqual(2, final["coverage"]["windowCount"])

    def test_failure_keeps_checkpoints_and_is_resumable(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            request = args(0, 21, 21)
            fake = FakeRequests()

            def bad_window(method, url, body):
                if url.endswith("/window"):
                    raise RuntimeError("deliberate local CPU failure")
                return fake(method, url, body)

            start_episode(request, root, "http://worker",
                          "http://spring", bad_window)
            failed = self._terminal(request, root)
            self.assertEqual("FAILED_RESUMABLE", failed["status"])
            self.assertIn("deliberate local CPU failure", failed["error"])
            self.assertEqual(0, failed["coverage"]["windowCount"])
            start_episode(request, root, "http://worker", "http://spring", fake)
            success = self._terminal(request, root)
            self.assertEqual("TRANSCRIPT_IMPORTED_NEEDS_TWO_PASS_REVIEW",
                             success["status"])
            self.assertEqual(1, len(fake.imports))

    def test_restarts_with_shorter_windows_reusing_mixed_size_cache(self):
        from whisperx_recovery import recover_window
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            fake = FakeRequests()
            request = args(0, 30, 99)
            recover_window(args(0, 30, 99), root, "http://worker", fake)
            recover_window(args(28, 58, 99), root, "http://worker", fake)
            recover_window(args(56, 70, 99), root, "http://worker", fake)
            self.assertEqual(3, fake.window_calls)
            original_call = fake.__call__
            requested_windows = []

            def record_calls(method, url, body):
                if url.endswith("/window"):
                    requested_windows.append((
                        body["startTimeSeconds"], body["endTimeSeconds"]
                    ))
                return original_call(method, url, body)

            request["windowDurationSeconds"] = 14
            started = start_episode(
                request, root, "http://worker", "http://spring",
                record_calls,
            )
            self.assertEqual("STARTED", started["status"])
            self.assertEqual(14, started["windowDurationSeconds"])
            final = self._terminal(request, root)
            self.assertEqual("TRANSCRIPT_IMPORTED_NEEDS_TWO_PASS_REVIEW",
                             final["status"])
            self.assertTrue(final["coverage"]["readyForImport"])
            self.assertEqual(6, final["coverage"]["windowCount"])
            self.assertEqual(
                [(68.0, 82.0), (80.0, 94.0), (92.0, 99.0)],
                requested_windows,
            )
            self.assertEqual(1, len(fake.imports))
            self.assertEqual("WHISPER_X", fake.imports[0]["engine"])

    def test_rejects_unsafe_window_duration_before_launch(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            fake = FakeRequests()
            for invalid in (0, 9.999, 30.001, "bad", True):
                request = args(0, 21, 21)
                request["windowDurationSeconds"] = invalid
                with self.assertRaises(ValueError):
                    start_episode(
                        request, root, "http://worker", "http://spring", fake
                    )
            self.assertEqual(0, fake.window_calls)

    def test_pause_inactive_does_not_deadlock(self):
        with tempfile.TemporaryDirectory() as folder:
            request = args(0, 21, 21)
            result = pause_episode(request, Path(folder))
            self.assertEqual("NOT_RUNNING", result["status"])
            self.assertEqual("NOT_STARTED", result["job"]["status"])


if __name__ == "__main__":
    unittest.main()
