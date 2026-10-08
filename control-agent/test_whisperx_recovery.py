import tempfile
import unittest
from pathlib import Path

from whisperx_recovery import (
    import_recovery, recover_window, recovery_status,
)


FINGERPRINT = "a" * 64
CONFIG = "b" * 64
RELATIVE = "Jujutsu Kaisen S03E09.mkv"


def args(start=0.0, end=12.0, duration=21.0):
    return {
        "sourceContentId": 95, "relativePath": RELATIVE,
        "expectedSourceFingerprint": FINGERPRINT,
        "modelOverride": "medium.en",
        "episodeDurationSeconds": duration,
        "startTimeSeconds": start, "endTimeSeconds": end,
    }


def window(body):
    start = body["startTimeSeconds"]
    end = body["endTimeSeconds"]
    text_start = start + 2
    return {
        "relativePath": RELATIVE,
        "sourceFingerprint": FINGERPRINT,
        "transcriptionConfigFingerprint": CONFIG,
        "windowStartTimeSeconds": start,
        "windowEndTimeSeconds": end,
        "audioStreamIndex": 1, "language": "en",
        "engine": "WHISPER_X", "model": "medium.en",
        "text": "Test.",
        "words": [{
            "wordIndex": 0, "text": "Test.",
            "startTimeSeconds": text_start,
            "endTimeSeconds": text_start + 0.4,
            "confidence": 0.8,
        }],
    }


class FakeRequests:
    def __init__(self):
        self.window_calls = 0
        self.imports = []

    def __call__(self, method, url, body):
        if url.endswith("/cache-key"):
            return {"httpStatus": 200, "body": {
                "sourceFingerprint": FINGERPRINT,
                "provider": "groq",
            }}
        if url.endswith("/window"):
            self.window_calls += 1
            return {"httpStatus": 200, "body": window(body)}
        if url.endswith("/import"):
            self.imports.append(body)
            return {"httpStatus": 200, "body": {
                "engine": body["engine"], "model": body["model"],
                "wordCount": len(body["words"]),
            }}
        raise AssertionError(f"unexpected request: {url}")


class LocalWhisperxRecoveryTest(unittest.TestCase):

    def test_checkpoint_then_cache_hit_without_second_cpu_request(self):
        with tempfile.TemporaryDirectory() as temp:
            fake = FakeRequests()
            first = recover_window(args(), Path(temp), "http://worker", fake)
            second = recover_window(args(), Path(temp), "http://worker", fake)
            self.assertEqual("CHECKPOINTED", first["status"])
            self.assertEqual("CACHED", second["status"])
            self.assertEqual(1, fake.window_calls)
            status = recovery_status(args(), Path(temp))
            self.assertFalse(status["readyForImport"])
            self.assertEqual([[12.0, 21.0]], status["uncovered"])

    def test_successful_import_requires_continuous_overlapping_windows(self):
        with tempfile.TemporaryDirectory() as temp:
            fake = FakeRequests()
            recover_window(args(0.0, 12.0), Path(temp), "http://worker", fake)
            recover_window(args(10.0, 21.0), Path(temp), "http://worker", fake)
            status = recovery_status(args(), Path(temp))
            self.assertTrue(status["readyForImport"])
            final = import_recovery(args(), Path(temp), "http://worker",
                                    "http://spring", fake)
            self.assertEqual("IMPORTED_FOR_VERIFICATION", final["status"])
            self.assertEqual("WHISPER_X", fake.imports[0]["engine"])
            self.assertEqual("medium.en", fake.imports[0]["model"])
            self.assertEqual([0, 1], [
                w["wordIndex"] for w in fake.imports[0]["words"]
            ])
            self.assertFalse(final["captionVerificationReady"])

    def test_import_fails_closed_on_missing_window(self):
        with tempfile.TemporaryDirectory() as temp:
            fake = FakeRequests()
            recover_window(args(), Path(temp), "http://worker", fake)
            with self.assertRaisesRegex(ValueError, "incomplete"):
                import_recovery(args(), Path(temp), "http://worker",
                                "http://spring", fake)
            self.assertEqual([], fake.imports)

    def test_rejects_global_groq_data_and_does_not_checkpoint(self):
        with tempfile.TemporaryDirectory() as temp:
            fake = FakeRequests()
            original = fake.__call__
            def wrong_engine(method, url, body):
                result = original(method, url, body)
                if url.endswith("/window"):
                    result["body"]["engine"] = "GROQ_WHISPER"
                return result
            with self.assertRaisesRegex(ValueError, "not from"):
                recover_window(args(), Path(temp), "http://worker", wrong_engine)
            self.assertFalse((Path(temp) / "whisperx-recovery").exists())

    def test_fail_on_source_fingerprint_change(self):
        with tempfile.TemporaryDirectory() as temp:
            fake = FakeRequests()
            def wrong_source(method, url, body):
                result = fake(method, url, body)
                if url.endswith("/cache-key"):
                    result["body"]["sourceFingerprint"] = "c" * 64
                return result
            with self.assertRaisesRegex(ValueError, "fingerprint changed"):
                recover_window(args(), Path(temp), "http://worker", wrong_source)
            self.assertEqual(0, fake.window_calls)

    def test_rejects_invalid_window_without_cpu_call(self):
        with tempfile.TemporaryDirectory() as temp:
            fake = FakeRequests()
            with self.assertRaisesRegex(ValueError, "between 0 and 30"):
                recover_window(args(0, 60), Path(temp), "http://worker", fake)
            self.assertEqual(0, fake.window_calls)


if __name__ == "__main__":
    unittest.main()
