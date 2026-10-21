"""Opt-in meme-control dispatch, no YouTube or arbitrary path operations."""
import unittest
from unittest.mock import patch

import app


class MemeControlTests(unittest.TestCase):
    @patch.object(app, "repo_file_json")
    def test_repo_file_dispatch_only_local_meme_endpoint(self, repo_file):
        request = {
            "formatType": "ANIME_MEME",
            "outputName": "meme-jjk-gojo-utahime-r1.mp4",
            "sourceUrl": "local-media:///episode.mkv",
            "clips": [],  # worker Pydantic validates actual clips
        }
        repo_file.return_value = request
        self.assertIn("media.render-meme-repo-file", app.MUTATING_ACTIONS)
        self.assertNotIn("media.render-meme-repo-file", app.NEXT_SHORT_START_GUARDED_ACTIONS)
        call = app.command_to_call(
            "media.render-meme-repo-file",
            {
                "repoFile": "docs/short-production-runs/meme-jjk-pilot.json",
                "ref": "feature/engagement-bait-cross-episode-render",
            },
        )
        self.assertEqual(call.method, "POST")
        self.assertTrue(call.url.endswith("/api/v1/media/render-meme-short"))
        self.assertEqual(call.body, request)
        repo_file.assert_called_once_with(
            "docs/short-production-runs/meme-jjk-pilot.json",
            "feature/engagement-bait-cross-episode-render",
        )

    @patch.object(app, "repo_file_json")
    def test_refuse_non_meme_or_cross_lane_output(self, repo_file):
        repo_file.return_value = {
            "formatType": "ANIME_MEME", "outputName": "source87-recap-part3.mp4",
        }
        with self.assertRaises(ValueError):
            app.command_to_call("media.render-meme-repo-file", {"repoFile": "docs/short-production-runs/a.json"})
        repo_file.return_value = {
            "formatType": "CREATIVE_RENDER", "outputName": "meme-test.mp4",
        }
        with self.assertRaises(ValueError):
            app.command_to_call("media.render-meme-repo-file", {"repoFile": "docs/short-production-runs/a.json"})


    @patch.object(app, "repo_file_json")
    def test_owner_approved_meme_archive_routes_only_to_scoped_meme_collection(self, repo_file):
        repo_file.return_value = {
            "formatType": "ANIME_MEME_ARCHIVE",
            "memeType": "Minor Inconvenience",
            "memeId": "M-MAHO-CARD-DECLINED-001",
            "familyId": "JJK-MEGUMI-WITH-THIS-TREASURE",
            "collectionRevision": "approved-r7-20261021",
            "sourceFileName": "meme-jjk-s02e17-mahoraga-card-declined-square-sdr-bold-r7.mp4",
            "expectedSha256": "c" * 64,
            "renderPlanRepoFile": "docs/short-production-runs/r7.json",
            "ownerApproved": True,
        }
        self.assertIn("media.meme-archive", app.MUTATING_ACTIONS)
        self.assertNotIn("media.meme-archive", app.NEXT_SHORT_START_GUARDED_ACTIONS)
        call = app.command_to_call("media.meme-archive", {
            "repoFile": "docs/short-production-runs/meme-archive-r7.json",
            "ref": "feature/engagement-bait-cross-episode-render",
        })
        self.assertEqual(call.method, "POST")
        self.assertTrue(call.url.endswith("/api/v1/media/meme/archive"))
        self.assertEqual(call.body["memeType"], "Minor Inconvenience")
        self.assertNotIn("formatType", call.body)

    @patch.object(app, "repo_file_json")
    def test_batch_one_archive_requires_manifest_and_preserves_category(self, repo_file):
        repo_file.return_value = {
            "formatType": "ANIME_MEME_ARCHIVE",
            "memeType": "Skill Issue",
            "batchName": "Batch One",
            "memeId": "M-POT-20261021-04",
            "familyId": "JJK-GOJO-READ-A-BOOK",
            "collectionRevision": "batch-one-04-r1-20261021",
            "sourceFileName": "meme-jjk-s02e02-gojo-math-read-a-book-square-sdr-bold-r1.mp4",
            "expectedSha256": "a" * 64,
            "renderPlanRepoFile": "docs/short-production-runs/meme04.json",
            "ownerApproved": True,
        }
        call = app.command_to_call("media.meme-archive", {
            "repoFile": "docs/short-production-runs/batchone04.json",
        })
        self.assertEqual(call.body["batchName"], "Batch One")
        self.assertEqual(call.body["memeType"], "Skill Issue")
        self.assertTrue(call.url.endswith("/api/v1/media/meme/archive"))
        repo_file.return_value["batchFolderPath"] = "C:\\unsafe"
        with self.assertRaises(ValueError):
            app.command_to_call("media.meme-archive", {
                "repoFile": "docs/short-production-runs/batchone04.json",
            })

    @patch.object(app, "repo_file_json")
    def test_meme_audio_inventory_is_read_only_and_has_no_arbitrary_paths(self, repo_file):
        call = app.command_to_call("media.meme-audio-list", {})
        self.assertEqual(call.method, "GET")
        self.assertTrue(call.url.endswith("/api/v1/media/meme/audio-list"))
        self.assertNotIn("media.meme-audio-list", app.MUTATING_ACTIONS)
        with self.assertRaises(ValueError):
            app.command_to_call("media.meme-audio-list", {"path": "/app/generated"})

    @patch.object(app, "repo_file_json")
    def test_meme_sound_preview_accepts_only_repo_hash_pinned_contract(self, repo_file):
        payload = {
            "formatType": "ANIME_MEME_SOUND_PREVIEW",
            "sourceFileName": "meme-jjk-s02e04-hollow-purple-mosquito-square-sdr-bold-r2.mp4",
            "sourceSha256": "a" * 64,
            "audioFileName": "sample.wav",
            "audioSha256": "b" * 64,
            "outputFileName": "meme-jjk-s02e04-hollow-purple-mosquito-square-sdr-bold-r2-soundtest-r1.mp4",
            "startSeconds": 0.0,
        }
        repo_file.return_value = payload
        self.assertIn("media.meme-sound-preview", app.MUTATING_ACTIONS)
        self.assertNotIn("media.meme-sound-preview", app.NEXT_SHORT_START_GUARDED_ACTIONS)
        call = app.command_to_call("media.meme-sound-preview", {
            "repoFile": "docs/short-production-runs/2026-10-21-meme-soundtest.json",
        })
        self.assertEqual(call.method, "POST")
        self.assertTrue(call.url.endswith("/api/v1/media/meme/sound-preview"))
        self.assertEqual(call.body, payload)
        repo_file.return_value = dict(payload, absolutePath="/tmp/audio.mp3")
        with self.assertRaises(ValueError):
            app.command_to_call("media.meme-sound-preview", {
                "repoFile": "docs/short-production-runs/2026-10-21-meme-soundtest.json",
            })

    @patch.object(app, "repo_file_json")
    def test_sound_preview_end_alignment_is_explicit_and_scoped(self, repo_file):
        payload = {
            "formatType": "ANIME_MEME_SOUND_PREVIEW",
            "sourceFileName": "meme-jjk-s02e17-captcha-vs-megumi-square-sdr-bold-r1.mp4",
            "sourceSha256": "a" * 64,
            "audioFileName": "High-Cortisol-vs-SnapYT.App.m4a",
            "audioSha256": "b" * 64,
            "outputFileName": "meme-jjk-s02e17-captcha-vs-megumi-square-sdr-bold-r1-soundtest-r2.mp4",
            "startSeconds": 0,
            "alignmentMode": "END_ALIGNED",
        }
        repo_file.return_value = payload
        call = app.command_to_call("media.meme-sound-preview", {
            "repoFile": "docs/short-production-runs/meme-tail-r2.json",
        })
        self.assertEqual(call.body["alignmentMode"], "END_ALIGNED")
        self.assertEqual(call.body["startSeconds"], 0)
        self.assertTrue(call.url.endswith("/api/v1/media/meme/sound-preview"))
        repo_file.return_value["alignmentMode"] = "LOOP_FOREVER"
        with self.assertRaisesRegex(ValueError, "alignment mode"):
            app.command_to_call("media.meme-sound-preview", {
                "repoFile": "docs/short-production-runs/meme-tail-r2.json",
            })

    @patch.object(app, "repo_file_json")
    def test_batch_one_flat_replace_requires_ten_manifest_entries_and_no_paths(self, repo_file):
        repo_file.return_value = {
            "formatType": "ANIME_MEME_BATCH_FLAT_V1",
            "batchName": "Batch One", "ownerApproved": True,
            "files": [{"sequence": n} for n in range(1, 11)],
        }
        call = app.command_to_call("media.meme-batch-flat-replace", {
            "repoFile": "docs/short-production-runs/potentialman-batch-flat.json",
        })
        self.assertEqual(call.method, "POST")
        self.assertTrue(call.url.endswith("/api/v1/media/meme/batch-flat-replace"))
        self.assertEqual(call.body["batchName"], "Batch One")
        self.assertEqual(len(call.body["files"]), 10)
        self.assertIn("media.meme-batch-flat-replace", app.MUTATING_ACTIONS)
        with self.assertRaises(ValueError):
            app.command_to_call("media.meme-batch-flat-replace", {
                "repoFile": "docs/short-production-runs/potentialman-batch-flat.json",
                "directory": "/app/generated/memes",
            })
        repo_file.return_value["batchName"] = "Batch Two"
        with self.assertRaisesRegex(ValueError, "owner-approved"):
            app.command_to_call("media.meme-batch-flat-replace", {
                "repoFile": "docs/short-production-runs/potentialman-batch-flat.json",
            })
        repo_file.return_value["batchName"] = "Batch One"
        repo_file.return_value["files"].pop()
        with self.assertRaisesRegex(ValueError, "owner-approved"):
            app.command_to_call("media.meme-batch-flat-replace", {
                "repoFile": "docs/short-production-runs/potentialman-batch-flat.json",
            })

    @patch.object(app, "repo_file_json")
    def test_meme_archive_rejects_non_approved_and_extra_args(self, repo_file):
        repo_file.return_value = {"formatType": "ANIME_MEME_ARCHIVE", "ownerApproved": False}
        with self.assertRaises(ValueError):
            app.command_to_call("media.meme-archive", {
                "repoFile": "docs/short-production-runs/meme-archive-r7.json",
            })
        with self.assertRaises(ValueError):
            app.command_to_call("media.meme-archive", {
                "repoFile": "docs/short-production-runs/meme-archive-r7.json",
                "path": "C:\\generated\\memes",
            })


if __name__ == "__main__":
    unittest.main()
