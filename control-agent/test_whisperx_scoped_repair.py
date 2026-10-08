import json
import tempfile
import unittest
from pathlib import Path

from whisperx_scoped_repair import (
    stage_window_result, preview_repair, import_repair,
)

FP = "a" * 64
CONFIG = "b" * 64
RAW = "c" * 64
BASE_CONFIG = "d" * 64


def args():
    return {
        "sourceContentId": 95, "relativePath": "episode.mkv",
        "expectedSourceFingerprint": FP, "modelOverride": "medium.en",
        "expectedRawTranscriptFingerprint": RAW,
        "replacements": [{
            "windowStartTimeSeconds": 0.0, "windowEndTimeSeconds": 10.0,
            "replaceStartTimeSeconds": 3.0, "replaceEndTimeSeconds": 4.0,
        }],
    }


def diagnostic():
    return {
        "relativePath": "episode.mkv",
        "sourceFingerprint": FP,
        "transcriptionConfigFingerprint": CONFIG,
        "windowStartTimeSeconds": 0.0, "windowEndTimeSeconds": 10.0,
        "audioStreamIndex": 1, "language": "en", "engine": "WHISPER_X",
        "model": "medium.en", "text": "repair", "words": [{
            "wordIndex": 0, "text": "repair",
            "startTimeSeconds": 3.2, "endTimeSeconds": 3.6,
            "confidence": 0.82,
        }],
    }


def original_context():
    return {
        "sourceContentId": 95,
        "sourceFingerprint": FP,
        "rawTranscriptFingerprint": RAW,
        "configFingerprint": BASE_CONFIG,
        "episodeDurationSeconds": 10.0,
        "audioStreamIndex": 1, "language": "en",
        "engine": "WHISPER_X", "modelName": "medium.en",
        "wordCount": 3,
        "words": [
            {"wordIndex": 0, "originalText": "before",
             "startTimeSeconds": 1, "endTimeSeconds": 1.3,
             "whisperConfidence": 0.8},
            {"wordIndex": 1, "originalText": "wrong",
             "startTimeSeconds": 3.1, "endTimeSeconds": 3.5,
             "whisperConfidence": 0.1},
            {"wordIndex": 2, "originalText": "after",
             "startTimeSeconds": 6, "endTimeSeconds": 6.3,
             "whisperConfidence": 0.8},
        ],
    }


class FakeRequests:
    def __init__(self):
        self.context = original_context()
        self.imports = []

    def __call__(self, method, url, body):
        if url.endswith("/cache-key"):
            return {"httpStatus": 200, "body": {
                "sourceFingerprint": FP,
            }}
        if url.endswith("/verification-context"):
            return {"httpStatus": 200, "body": self.context}
        if url.endswith("/import"):
            self.imports.append(body)
            return {"httpStatus": 200, "body": {
                "engine": body["engine"],
                "configFingerprint": body["transcriptionConfigFingerprint"],
                "wordCount": len(body["words"]),
            }}
        raise AssertionError(f"unrecognized request {method} {url}")


class ScopedRepairTest(unittest.TestCase):
    def test_stage_preview_requires_explicit_matching_approval_for_import(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            request = FakeRequests()
            settings = args()
            stage = stage_window_result(
                {**settings, "windowResult": diagnostic(),
                 "controlEvidenceIssue": 2086}, root,
                "http://worker", request,
            )
            self.assertEqual("STAGED", stage["status"])
            cache_hit = stage_window_result(
                {**settings, "windowResult": diagnostic(),
                 "controlEvidenceIssue": 2086}, root,
                "http://worker", request,
            )
            self.assertEqual("CACHED", cache_hit["status"])
            preview = preview_repair(settings, root, "http://spring", request)
            self.assertEqual("PREVIEW_ONLY_NOT_IMPORTED", preview["status"])
            self.assertEqual(3, preview["originalWordCount"])
            self.assertEqual(1, preview["removedOldWords"])
            self.assertEqual(1, preview["addedAlignedWords"])
            self.assertEqual(3, preview["proposedWordCount"])
            self.assertEqual([], request.imports)
            with self.assertRaisesRegex(ValueError, "approvedPreviewFingerprint"):
                import_repair(settings, root, "http://spring", request)
            with self.assertRaisesRegex(ValueError, "explicitly approved"):
                import_repair({
                    **settings, "approvedPreviewFingerprint": preview["previewFingerprint"],
                }, root, "http://spring", request)
            result = import_repair({
                **settings, "approvedPreviewFingerprint": preview["previewFingerprint"],
                "approvedEvidenceIssues": [2086],
            }, root, "http://spring", request)
            self.assertEqual(
                "REVISED_TRANSCRIPT_IMPORTED_NEEDS_TWO_PASS_REVIEW", result["status"]
            )
            self.assertTrue(result["originalBaselinePreserved"])
            self.assertFalse(result["captionVerificationReady"])
            self.assertEqual(
                ["before", "repair", "after"],
                [word["text"] for word in request.imports[0]["words"]],
            )
            self.assertEqual(
                [0, 1, 2],
                [word["wordIndex"] for word in request.imports[0]["words"]],
            )
            self.assertNotEqual(BASE_CONFIG, request.imports[0]["transcriptionConfigFingerprint"])

    def test_rejects_stale_fingerprint_and_window_provenance(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            request = FakeRequests()
            settings = args()
            with self.assertRaisesRegex(ValueError, "local WhisperX"):
                bad = diagnostic()
                bad["engine"] = "GROQ_WHISPER"
                stage_window_result({
                    **settings, "windowResult": bad,
                    "controlEvidenceIssue": 2086,
                }, root, "http://worker", request)
            self.assertEqual([], list(root.rglob("*.json")))
            stage_window_result({
                **settings, "windowResult": diagnostic(),
                "controlEvidenceIssue": 2086,
            }, root, "http://worker", request)
            with self.assertRaisesRegex(ValueError, "fingerprint changed"):
                preview_repair({
                    **settings, "expectedRawTranscriptFingerprint": "e" * 64,
                }, root, "http://spring", request)
            with self.assertRaisesRegex(ValueError, "overlap"):
                preview_repair({
                    **settings, "replacements": settings["replacements"] * 2,
                }, root, "http://spring", request)

    def test_no_split_original_word_and_no_unstaged_window(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            request = FakeRequests()
            settings = args()
            with self.assertRaisesRegex(ValueError, "No staged"):
                preview_repair(settings, root, "http://spring", request)
            stage_window_result({
                **settings, "windowResult": diagnostic(),
                "controlEvidenceIssue": 2086,
            }, root, "http://worker", request)
            with self.assertRaisesRegex(ValueError, "cuts an existing"):
                preview_repair({
                    **settings,
                    "replacements": [{
                        **settings["replacements"][0],
                        "replaceStartTimeSeconds": 3.25,
                    }],
                }, root, "http://spring", request)


if __name__ == "__main__":
    unittest.main()
