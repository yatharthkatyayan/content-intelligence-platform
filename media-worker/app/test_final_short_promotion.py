"""Regression tests for the manual QA-pass final-artifact export."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from fastapi import HTTPException
from pydantic import ValidationError

from app.final_short_promotion import (
    PromoteFinalShortRequest, promote_final_short,
)


class FinalShortPromotionTests(unittest.TestCase):
    def setUp(self):
        self._temp = tempfile.TemporaryDirectory()
        self.addCleanup(self._temp.cleanup)
        root = Path(self._temp.name)
        self.videos = root / "videos"
        self.videos.mkdir()
        self.final = root / "final"
        self.first_name = "content-94-moment-hook-candidate-1-naoya-eg-r90e980ca.mp4"
        self.first_bytes = b"qa approved render v2"
        (self.videos / self.first_name).write_bytes(self.first_bytes)
        self.first_hash = hashlib.sha256(self.first_bytes).hexdigest()

    def request(self, **changes):
        data = {
            "sourceContentId": 94, "candidateIndex": 1, "mediaJobId": 36,
            "sourceFileName": self.first_name, "expectedSha256": self.first_hash,
            "qaStatus": "PASS", "overallScore": 8.5, "hookScore": 8.3,
            "pacingScore": 8.2, "criticalDefects": False,
            "qaEvidencePath": "docs/GENERATED_SHORT_SCORES.md",
        }
        data.update(changes)
        return PromoteFinalShortRequest(**data)

    def test_approved_master_is_copied_and_source_is_unchanged(self):
        answer = promote_final_short(self.request(), self.videos, self.final)
        final_path = self.final / "content-94-moment-hook-candidate-1-final.mp4"
        self.assertEqual("PROMOTED", answer["status"])
        self.assertEqual(self.first_bytes, final_path.read_bytes())
        self.assertEqual(self.first_bytes, (self.videos / self.first_name).read_bytes())
        manifest = json.loads(Path(str(final_path) + ".json").read_text())
        self.assertEqual(36, manifest["mediaJobId"])
        self.assertFalse(manifest["youtubeUploadPerformed"])
        self.assertEqual(self.first_hash, manifest["sha256"])
        repeat = promote_final_short(self.request(), self.videos, self.final)
        self.assertEqual("ALREADY_PRESENT", repeat["status"])

    def test_fail_closed_on_wrong_hash_rejected_scores_and_critical_defects(self):
        with self.assertRaises(HTTPException) as mismatch:
            promote_final_short(
                self.request(expectedSha256="0" * 64), self.videos, self.final,
            )
        self.assertEqual(409, mismatch.exception.status_code)
        for kwargs in (
            {"overallScore": 8.4}, {"hookScore": 7.9},
            {"pacingScore": 7.9}, {"qaStatus": "HOLD"},
        ):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValidationError):
                self.request(**kwargs)
        with self.assertRaises(HTTPException):
            promote_final_short(
                self.request(criticalDefects=True), self.videos, self.final,
            )
        self.assertFalse(self.final.exists())

    def test_reject_traversal_wrong_candidate_or_unproven_review(self):
        for data in (
            {"sourceFileName": "../bad.mp4"},
            {"sourceFileName": "content-95-moment-hook-candidate-1-v1.mp4"},
            {"qaEvidencePath": "../docs/fake.md"},
        ):
            with self.subTest(data=data), self.assertRaises(HTTPException):
                promote_final_short(self.request(**data), self.videos, self.final)
        self.assertFalse(self.final.exists())

    def test_supersede_requires_existing_sha_and_keeps_previous_render(self):
        promote_final_short(self.request(), self.videos, self.final)
        second = "content-94-moment-hook-candidate-1-naoya-eg-rnewrevision.mp4"
        new_bytes = b"later qa approved source revision"
        (self.videos / second).write_bytes(new_bytes)
        new_sha = hashlib.sha256(new_bytes).hexdigest()
        new_request = self.request(
            sourceFileName=second, expectedSha256=new_sha, mediaJobId=41,
            overallScore=8.9, hookScore=9.0, pacingScore=8.4,
        )
        with self.assertRaises(HTTPException) as collision:
            promote_final_short(new_request, self.videos, self.final)
        self.assertEqual(409, collision.exception.status_code)
        result = promote_final_short(
            self.request(
                sourceFileName=second, expectedSha256=new_sha, mediaJobId=41,
                overallScore=8.9, hookScore=9.0, pacingScore=8.4,
                expectedExistingSha256=self.first_hash,
            ), self.videos, self.final,
        )
        self.assertEqual("PROMOTED", result["status"])
        self.assertEqual(self.first_hash, result["previousFinalSha256"])
        self.assertEqual(self.first_bytes, (self.videos / self.first_name).read_bytes())
        self.assertEqual(
            new_bytes,
            (self.final / "content-94-moment-hook-candidate-1-final.mp4").read_bytes(),
        )


if __name__ == "__main__":
    unittest.main()
