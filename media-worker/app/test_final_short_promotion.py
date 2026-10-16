"""Regression tests for the manual QA-pass final-artifact export."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi import HTTPException
from pydantic import ValidationError

from app.final_short_promotion import (
    PromoteFinalShortRequest, promote_final_short,
    PromoteSource119DirectReviewRequest,
    promote_reviewed_source119_direct_render,
    PromoteSource119V57DirectReviewRequest,
    promote_reviewed_source119_v57_direct_render,
    PromoteSource119UroV1DirectReviewRequest,
    PromoteSource119UroV3DirectReviewRequest,
    PromoteSource119UroV4DirectReviewRequest,
    promote_reviewed_source119_uro_v1_direct_render,
    promote_reviewed_source119_uro_v3_direct_render,
    promote_reviewed_source119_uro_v4_direct_render,
)
from app import final_short_promotion as promotion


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


class Source119DirectReviewedPromotionTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        root = Path(self._tmp.name)
        self.videos = root / "videos"
        self.videos.mkdir()
        self.final = root / "final"
        self.data = b"fake fixture for Ryu v5 direct render provenance"
        self.sha = hashlib.sha256(self.data).hexdigest()
        (self.videos / promotion.SOURCE119_RYU_V5_NAME).write_bytes(self.data)

    def req(self, **changes):
        data = {
            "sourceContentId": 119, "candidateIndex": 0,
            "renderControlIssueNumber": 3962,
            "renderRepoFile": promotion.SOURCE119_RYU_V5_RENDER_REQUEST,
            "sourceFileName": promotion.SOURCE119_RYU_V5_NAME,
            "expectedSha256": promotion.SOURCE119_RYU_V5_SHA256,
            "qaEvidencePath": promotion.SOURCE119_RYU_V5_QA,
            "qaStatus": "PASS",
            "overallScore": 8.6, "hookScore": 8.1,
            "pacingScore": 8.4, "criticalDefects": False,
        }
        data.update(changes)
        return PromoteSource119DirectReviewRequest(**data)

    def test_atomic_copy_preserves_direct_render_identity_and_never_uploads(self):
        # Literal request validation pins the real reviewed SHA. Construct
        # the request BEFORE temporarily patching the filesystem hash fixture.
        approved = self.req()
        with patch.object(promotion, "SOURCE119_RYU_V5_SHA256", self.sha):
            result = promote_reviewed_source119_direct_render(
                approved, self.videos, self.final
            )
            self.assertEqual("PROMOTED", result["status"])
            dest = self.final / promotion.SOURCE119_RYU_V5_FINAL
            self.assertEqual(self.data, dest.read_bytes())
            self.assertEqual(self.data,
                             (self.videos / promotion.SOURCE119_RYU_V5_NAME).read_bytes())
            manifest = json.loads(Path(str(dest) + ".json").read_text())
            self.assertIsNone(manifest["mediaJobId"])
            self.assertEqual(3962, manifest["renderControlIssueNumber"])
            self.assertEqual("GITHUB_CONTROL_REPO_CREATIVE_RENDER",
                             manifest["renderProvenanceType"])
            self.assertFalse(manifest["youtubeUploadPerformed"])
            self.assertFalse(manifest["rightsApprovalGuaranteed"])
            self.assertEqual(
                "ALREADY_PRESENT",
                promote_reviewed_source119_direct_render(
                    approved, self.videos, self.final
                )["status"]
            )

    def test_wrong_source_hash_and_existing_collision_fail_closed(self):
        with self.assertRaises(HTTPException) as error:
            promote_reviewed_source119_direct_render(
                self.req(), self.videos, self.final
            )
        self.assertEqual(409, error.exception.status_code)
        self.assertFalse(self.final.exists())
        approved = self.req()
        with patch.object(promotion, "SOURCE119_RYU_V5_SHA256", self.sha):
            self.final.mkdir()
            collision = self.final / promotion.SOURCE119_RYU_V5_FINAL
            collision.write_bytes(b"different approved revision")
            with self.assertRaises(HTTPException) as second:
                promote_reviewed_source119_direct_render(
                    approved, self.videos, self.final
                )
            self.assertEqual(409, second.exception.status_code)
            self.assertEqual(b"different approved revision",
                             collision.read_bytes())

    def test_wrong_or_fabricated_control_receipt_is_rejected(self):
        for alterations in [
            {"renderControlIssueNumber": 41},
            {"sourceContentId": 94},
            {"candidateIndex": 1},
            {"qaStatus": "FAILED"},
            {"criticalDefects": True},
            {"hookScore": 7.9},
            {"sourceFileName": "content-119-moment-hook-candidate-0-fake.mp4"},
            {"qaEvidencePath": "docs/any-other.md"},
        ]:
            with self.subTest(alterations=alterations), self.assertRaises(ValidationError):
                self.req(**alterations)

class Source119V57DirectReviewedPromotionTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        root = Path(self._tmp.name)
        self.videos = root / "videos"
        self.videos.mkdir()
        self.final = root / "final"
        self.bytes = b"new verified source119 v5.7 render with original audio"
        self.sha = hashlib.sha256(self.bytes).hexdigest()
        (self.videos / promotion.SOURCE119_RYU_V57_NAME).write_bytes(self.bytes)

    def req(self, **changes):
        data = {
            "sourceContentId": 119, "candidateIndex": 0,
            "renderControlIssueNumber": 4238,
            "renderRepoFile": promotion.SOURCE119_RYU_V57_RENDER_REQUEST,
            "sourceFileName": promotion.SOURCE119_RYU_V57_NAME,
            "expectedSha256": self.sha,
            "qaEvidencePath": promotion.SOURCE119_RYU_V57_QA,
            "qaStatus": "PASS",
            "overallScore": 8.5, "hookScore": 8.7,
            "pacingScore": 8.3, "criticalDefects": False,
        }
        data.update(changes)
        return PromoteSource119V57DirectReviewRequest(**data)

    def test_atomic_promotion_has_real_control_lineage_and_preserves_prior_master(self):
        self.final.mkdir()
        original_v5 = self.final / promotion.SOURCE119_RYU_V5_FINAL
        original_v5.write_bytes(b"previous accepted v5 immutable")
        actual = promote_reviewed_source119_v57_direct_render(
            self.req(), self.videos, self.final
        )
        self.assertEqual("PROMOTED", actual["status"])
        self.assertIsNone(actual["mediaJobId"])
        self.assertFalse(actual["youtubeUploadPerformed"])
        self.assertEqual(4238, actual["renderControlIssueNumber"])
        self.assertEqual(self.sha, actual["sha256"])
        self.assertEqual(b"previous accepted v5 immutable", original_v5.read_bytes())
        new_file = self.final / promotion.SOURCE119_RYU_V57_FINAL
        self.assertEqual(self.bytes, new_file.read_bytes())
        self.assertEqual(self.bytes, (self.videos / promotion.SOURCE119_RYU_V57_NAME).read_bytes())
        manifest = json.loads(Path(str(new_file) + ".json").read_text())
        self.assertEqual(self.sha, manifest["sha256"])
        self.assertEqual(promotion.SOURCE119_RYU_V57_QA, manifest["qaEvidencePath"])
        repeat = promote_reviewed_source119_v57_direct_render(
            self.req(), self.videos, self.final
        )
        self.assertEqual("ALREADY_PRESENT", repeat["status"])

    def test_tampered_source_or_wrong_hash_is_refused_before_copy(self):
        with self.assertRaises(HTTPException) as error:
            promote_reviewed_source119_v57_direct_render(
                self.req(expectedSha256="0" * 64), self.videos, self.final
            )
        self.assertEqual(409, error.exception.status_code)
        self.assertFalse(self.final.exists())

    def test_fake_lineage_failed_qa_and_wrong_score_are_refused(self):
        for bad in (
            {"renderControlIssueNumber": 4221},
            {"sourceFileName": promotion.SOURCE119_RYU_V5_NAME},
            {"qaStatus": "FAILED"},
            {"criticalDefects": True},
            {"overallScore": 8.49},
            {"hookScore": 7.9},
            {"pacingScore": 7.9},
        ):
            with self.subTest(bad=bad), self.assertRaises(ValidationError):
                self.req(**bad)

class Source119UroV1DirectReviewedPromotionTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        root = Path(self._tmp.name)
        self.videos = root / "videos"
        self.videos.mkdir()
        self.final = root / "final"
        self.bytes = b"new verified source119 Uro production v1 render with original audio"
        self.sha = hashlib.sha256(self.bytes).hexdigest()
        (self.videos / promotion.SOURCE119_URO_V1_NAME).write_bytes(self.bytes)

    def req(self, **changes):
        data = {
            "sourceContentId": 119, "candidateIndex": 2,
            "renderControlIssueNumber": 4288,
            "renderRepoFile": promotion.SOURCE119_URO_V1_RENDER_REQUEST,
            "sourceFileName": promotion.SOURCE119_URO_V1_NAME,
            "expectedSha256": self.sha,
            "qaEvidencePath": promotion.SOURCE119_URO_V1_QA,
            "qaStatus": "PASS",
            "overallScore": 8.5, "hookScore": 8.7,
            "pacingScore": 8.3, "criticalDefects": False,
        }
        data.update(changes)
        return PromoteSource119UroV1DirectReviewRequest(**data)

    def test_atomic_promotion_has_real_control_lineage_and_preserves_prior_master(self):
        self.final.mkdir()
        original_v5 = self.final / promotion.SOURCE119_RYU_V5_FINAL
        original_v5.write_bytes(b"previous accepted v5 immutable")
        actual = promote_reviewed_source119_uro_v1_direct_render(
            self.req(), self.videos, self.final
        )
        self.assertEqual("PROMOTED", actual["status"])
        self.assertIsNone(actual["mediaJobId"])
        self.assertFalse(actual["youtubeUploadPerformed"])
        self.assertEqual(4288, actual["renderControlIssueNumber"])
        self.assertEqual(self.sha, actual["sha256"])
        self.assertEqual(b"previous accepted v5 immutable", original_v5.read_bytes())
        new_file = self.final / promotion.SOURCE119_URO_V1_FINAL
        self.assertEqual(self.bytes, new_file.read_bytes())
        self.assertEqual(self.bytes, (self.videos / promotion.SOURCE119_URO_V1_NAME).read_bytes())
        manifest = json.loads(Path(str(new_file) + ".json").read_text())
        self.assertEqual(self.sha, manifest["sha256"])
        self.assertEqual(promotion.SOURCE119_URO_V1_QA, manifest["qaEvidencePath"])
        repeat = promote_reviewed_source119_uro_v1_direct_render(
            self.req(), self.videos, self.final
        )
        self.assertEqual("ALREADY_PRESENT", repeat["status"])

    def test_tampered_source_or_wrong_hash_is_refused_before_copy(self):
        with self.assertRaises(HTTPException) as error:
            promote_reviewed_source119_uro_v1_direct_render(
                self.req(expectedSha256="0" * 64), self.videos, self.final
            )
        self.assertEqual(409, error.exception.status_code)
        self.assertFalse(self.final.exists())

    def test_fake_lineage_failed_qa_and_wrong_score_are_refused(self):
        for bad in (
            {"renderControlIssueNumber": 4238},
            {"sourceFileName": promotion.SOURCE119_RYU_V5_NAME},
            {"qaStatus": "FAILED"},
            {"criticalDefects": True},
            {"overallScore": 8.49},
            {"hookScore": 7.9},
            {"pacingScore": 7.9},
        ):
            with self.subTest(bad=bad), self.assertRaises(ValidationError):
                self.req(**bad)


class Source119UroV3DirectReviewedPromotionTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        root = Path(self._tmp.name)
        self.videos = root / "videos"
        self.videos.mkdir()
        self.final = root / "final"
        self.bytes = b"new verified source119 Uro production v3 render with original audio"
        self.sha = hashlib.sha256(self.bytes).hexdigest()
        (self.videos / promotion.SOURCE119_URO_V3_NAME).write_bytes(self.bytes)

    def req(self, **changes):
        data = {
            "sourceContentId": 119, "candidateIndex": 2,
            "renderControlIssueNumber": 4316,
            "renderRepoFile": promotion.SOURCE119_URO_V3_RENDER_REQUEST,
            "sourceFileName": promotion.SOURCE119_URO_V3_NAME,
            "expectedSha256": self.sha,
            "qaEvidencePath": promotion.SOURCE119_URO_V3_QA,
            "qaStatus": "PASS",
            "overallScore": 8.5, "hookScore": 8.7,
            "pacingScore": 8.3, "criticalDefects": False,
        }
        data.update(changes)
        return PromoteSource119UroV3DirectReviewRequest(**data)

    def test_atomic_promotion_has_real_control_lineage_and_preserves_prior_master(self):
        self.final.mkdir()
        original_v5 = self.final / promotion.SOURCE119_RYU_V5_FINAL
        original_v5.write_bytes(b"previous accepted v5 immutable")
        actual = promote_reviewed_source119_uro_v3_direct_render(
            self.req(), self.videos, self.final
        )
        self.assertEqual("PROMOTED", actual["status"])
        self.assertIsNone(actual["mediaJobId"])
        self.assertFalse(actual["youtubeUploadPerformed"])
        self.assertEqual(4316, actual["renderControlIssueNumber"])
        self.assertEqual(self.sha, actual["sha256"])
        self.assertEqual(b"previous accepted v5 immutable", original_v5.read_bytes())
        new_file = self.final / promotion.SOURCE119_URO_V3_FINAL
        self.assertEqual(self.bytes, new_file.read_bytes())
        self.assertEqual(self.bytes, (self.videos / promotion.SOURCE119_URO_V3_NAME).read_bytes())
        manifest = json.loads(Path(str(new_file) + ".json").read_text())
        self.assertEqual(self.sha, manifest["sha256"])
        self.assertEqual(promotion.SOURCE119_URO_V3_QA, manifest["qaEvidencePath"])
        repeat = promote_reviewed_source119_uro_v3_direct_render(
            self.req(), self.videos, self.final
        )
        self.assertEqual("ALREADY_PRESENT", repeat["status"])

    def test_tampered_source_or_wrong_hash_is_refused_before_copy(self):
        with self.assertRaises(HTTPException) as error:
            promote_reviewed_source119_uro_v3_direct_render(
                self.req(expectedSha256="0" * 64), self.videos, self.final
            )
        self.assertEqual(409, error.exception.status_code)
        self.assertFalse(self.final.exists())

    def test_fake_lineage_failed_qa_and_wrong_score_are_refused(self):
        for bad in (
            {"renderControlIssueNumber": 4238},
            {"sourceFileName": promotion.SOURCE119_RYU_V5_NAME},
            {"qaStatus": "FAILED"},
            {"criticalDefects": True},
            {"overallScore": 8.49},
            {"hookScore": 7.9},
            {"pacingScore": 7.9},
        ):
            with self.subTest(bad=bad), self.assertRaises(ValidationError):
                self.req(**bad)


class Source119UroV4DirectReviewedPromotionTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        root = Path(self._tmp.name)
        self.videos = root / "videos"
        self.videos.mkdir()
        self.final = root / "final"
        self.bytes = b"new verified source119 Uro production v4 render with original audio"
        self.sha = hashlib.sha256(self.bytes).hexdigest()
        (self.videos / promotion.SOURCE119_URO_V4_NAME).write_bytes(self.bytes)

    def req(self, **changes):
        data = {
            "sourceContentId": 119, "candidateIndex": 2,
            "renderControlIssueNumber": 4340,
            "renderRepoFile": promotion.SOURCE119_URO_V4_RENDER_REQUEST,
            "sourceFileName": promotion.SOURCE119_URO_V4_NAME,
            "expectedSha256": self.sha,
            "qaEvidencePath": promotion.SOURCE119_URO_V4_QA,
            "qaStatus": "PASS",
            "overallScore": 8.5, "hookScore": 8.7,
            "pacingScore": 8.3, "criticalDefects": False,
        }
        data.update(changes)
        return PromoteSource119UroV4DirectReviewRequest(**data)

    def test_atomic_promotion_has_real_control_lineage_and_preserves_prior_master(self):
        self.final.mkdir()
        original_v5 = self.final / promotion.SOURCE119_RYU_V5_FINAL
        original_v5.write_bytes(b"previous accepted v5 immutable")
        actual = promote_reviewed_source119_uro_v4_direct_render(
            self.req(), self.videos, self.final
        )
        self.assertEqual("PROMOTED", actual["status"])
        self.assertIsNone(actual["mediaJobId"])
        self.assertFalse(actual["youtubeUploadPerformed"])
        self.assertEqual(4340, actual["renderControlIssueNumber"])
        self.assertEqual(self.sha, actual["sha256"])
        self.assertEqual(b"previous accepted v5 immutable", original_v5.read_bytes())
        new_file = self.final / promotion.SOURCE119_URO_V4_FINAL
        self.assertEqual(self.bytes, new_file.read_bytes())
        self.assertEqual(self.bytes, (self.videos / promotion.SOURCE119_URO_V4_NAME).read_bytes())
        manifest = json.loads(Path(str(new_file) + ".json").read_text())
        self.assertEqual(self.sha, manifest["sha256"])
        self.assertEqual(promotion.SOURCE119_URO_V4_QA, manifest["qaEvidencePath"])
        repeat = promote_reviewed_source119_uro_v4_direct_render(
            self.req(), self.videos, self.final
        )
        self.assertEqual("ALREADY_PRESENT", repeat["status"])

    def test_tampered_source_or_wrong_hash_is_refused_before_copy(self):
        with self.assertRaises(HTTPException) as error:
            promote_reviewed_source119_uro_v4_direct_render(
                self.req(expectedSha256="0" * 64), self.videos, self.final
            )
        self.assertEqual(409, error.exception.status_code)
        self.assertFalse(self.final.exists())

    def test_fake_lineage_failed_qa_and_wrong_score_are_refused(self):
        for bad in (
            {"renderControlIssueNumber": 4238},
            {"sourceFileName": promotion.SOURCE119_RYU_V5_NAME},
            {"qaStatus": "FAILED"},
            {"criticalDefects": True},
            {"overallScore": 8.49},
            {"hookScore": 7.9},
            {"pacingScore": 7.9},
        ):
            with self.subTest(bad=bad), self.assertRaises(ValidationError):
                self.req(**bad)


if __name__ == "__main__":
    unittest.main()
