import io
import zipfile
import unittest
from unittest.mock import patch

import subdl_caption_probe as probe


def make_zip(files):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w", compression=zipfile.ZIP_DEFLATED) as out:
        for name, body in files.items():
            out.writestr(name, body)
    return stream.getvalue()


class _FakeResponse:
    def __init__(self, blob):
        self.blob = blob
        self.headers = {"Content-Length": str(len(blob))}
    def __enter__(self):
        return self
    def __exit__(self, exc_type, exc, tb):
        pass
    def geturl(self):
        return "https://dl.subdl.com/subtitle/3723545-8644817"
    def read(self, length):
        return self.blob[:length]


class _FakeOpener:
    def __init__(self, blob):
        self.blob = blob
        self.called = False
    def open(self, req, timeout):
        assert req.full_url == "https://dl.subdl.com/subtitle/3723545-8644817"
        assert timeout <= 30
        self.called = True
        return _FakeResponse(self.blob)


class SubDLInspectorTest(unittest.TestCase):
    def test_select_exact_season_episode_and_preserve_candidate_only(self):
        blob = make_zip({
            "S02/Jujutsu.Kaisen.S02E01.English.Dub.CC.srt": "1\n00:00:01,000 --> 00:00:02,000\nWRONG EPISODE\n",
            "S02/Jujutsu.Kaisen.S02E02.CR.English.Dub.CC.srt": "1\n00:00:01,000 --> 00:00:02,000\nSOURCE CANDIDATE\n",
            "S02/Jujutsu.Kaisen.S02E03.English.Dub.CC.srt": "1\n00:00:01,000 --> 00:00:02,000\nOTHER\n",
        })
        mock = _FakeOpener(blob)
        with patch.object(probe, "build_opener", return_value=mock):
            actual = probe.inspect_subdl_cc_archive({
                "releaseId": "3723545-8644817",
                "seasonNumber": 2,
                "episodeNumber": 2,
                "maxChars": 1000
            })
        self.assertTrue(mock.called)
        self.assertEqual("UNVERIFIED_DUB_CAPTION_CANDIDATE_READ", actual["status"])
        self.assertFalse(actual["automaticLexicalApproval"])
        self.assertIn("SOURCE CANDIDATE", actual["text"])
        self.assertNotIn("WRONG EPISODE", actual["text"])
        self.assertEqual(3, len(actual["candidateFiles"]))

    def test_invalid_release_id_rejected_before_network(self):
        for value in ["http://127.0.0.1/", "../../private", "12-3?foo=bar", "abc", "1-2/path"]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                probe.inspect_subdl_cc_archive({"releaseId": value, "episodeNumber": 2})

    def test_invalid_episode_bounds_and_output_bounds(self):
        for args in [
            {"releaseId": "3723545-8644817", "episodeNumber": True},
            {"releaseId": "3723545-8644817", "episodeNumber": 0},
            {"releaseId": "3723545-8644817", "episodeNumber": 100},
            {"releaseId": "3723545-8644817", "episodeNumber": 2, "maxChars": 200000},
        ]:
            with self.assertRaises(ValueError):
                probe.inspect_subdl_cc_archive(args)

    def test_ambiguous_episode_entry_never_selected(self):
        blob = make_zip({
            "Jujutsu.Kaisen.S02E02.En.CC.srt": "abc",
            "Jujutsu.Kaisen.S02E02.En.SDH.srt": "def",
        })
        with patch.object(probe, "build_opener", return_value=_FakeOpener(blob)):
            out = probe.inspect_subdl_cc_archive({
                "releaseId": "3723545-8644817", "episodeNumber": 2
            })
        self.assertEqual("EPISODE_FILE_NOT_UNIQUELY_IDENTIFIED", out["status"])
        self.assertEqual(2, out["matchingCount"])

    def test_reject_oversized_or_non_zip(self):
        with patch.object(probe, "build_opener", return_value=_FakeOpener(b"not-a-zip")):
            with self.assertRaises(ValueError):
                probe.inspect_subdl_cc_archive({
                    "releaseId": "3723545-8644817", "episodeNumber": 2
                })

    def test_path_redirects_cannot_escape_allowlisted_domain(self):
        handler = probe._RestrictedRedirects()
        with self.assertRaises(ValueError):
            handler.redirect_request(None, None, 302, "Found", {},
                                     "http://127.0.0.1/secret")


if __name__ == "__main__":
    unittest.main()
