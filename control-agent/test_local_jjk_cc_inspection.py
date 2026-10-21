import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import app


class JjkCcInspectorTests(unittest.TestCase):
    def test_inventory_and_srt_timed_cue_window(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "generated" / "cc" / "jjk"
            path = root / "Season 02" / "E05.srt"
            path.parent.mkdir(parents=True)
            path.write_text("1\n00:13:09,500 --> 00:13:12,400\nSpeaker A: Hello!\n\n2\n00:13:13,000 --> 00:13:15,000\nSpeaker B: World.\n", encoding="utf-8")
            original_path = app.inspect_local_jjk_cc.__code__.co_filename
            with patch.object(app, "Path", Path):
                # Inspection is pinned to /app/generated; test logic uses a small
                # temporary filesystem through a temporary patch of Path constructor.
                real_path = Path
                def patched_path(s, *args):
                    if s == "/app/generated":
                        return real_path(temp) / "generated"
                    return real_path(s, *args)
                with patch.object(app, "Path", side_effect=patched_path):
                    inventory = app.inspect_local_jjk_cc({"mode": "inventory"})
                    self.assertEqual(1, inventory["count"])
                    result = app.inspect_local_jjk_cc({
                        "mode": "cues",
                        "relativePath": "Season 02/E05.srt",
                        "startTimeSeconds": 789,
                        "endTimeSeconds": 794,
                    })
            self.assertEqual("CUES_READ_RESEARCH_ONLY", result["status"])
            self.assertEqual(2, result["totalCueCount"])
            self.assertEqual("Speaker A: Hello!", result["cues"][0]["text"])
            self.assertEqual(789.5, result["cues"][0]["startTimeSeconds"])
            self.assertEqual("Speaker B: World.", result["cues"][1]["text"])

    def test_rejects_escape_and_symlink(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "generated" / "cc" / "jjk"
            root.mkdir(parents=True)
            src = Path(temp) / "secret.srt"
            src.write_text("secret", encoding="utf-8")
            (root / "escape.srt").symlink_to(src)
            original = Path
            with patch.object(app, "Path", side_effect=lambda p, *args: (original(temp) / "generated") if p == "/app/generated" else original(p, *args)):
                with self.assertRaises(ValueError):
                    app.inspect_local_jjk_cc({"mode": "cues", "relativePath": "../secret.srt"})
                with self.assertRaises(ValueError):
                    app.inspect_local_jjk_cc({"mode": "cues", "relativePath": "escape.srt"})


if __name__ == "__main__":
    unittest.main()
