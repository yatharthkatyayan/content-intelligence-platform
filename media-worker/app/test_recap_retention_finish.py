import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from .recap_retention_finish import (
    PARTS,
    BRANDED_PARTS,
    PART3_BLACK_REPLACEMENTS,
    _filters,
    _make_command,
    render_recap_white_brand_finish,
    render_recap_retention_fix,
)


class SendaiRetentionFinishTests(unittest.TestCase):
    def test_fixes_are_pinned_to_three_independent_source_file_hashes(self):
        self.assertEqual(set(PARTS), {1, 2, 3})
        self.assertEqual(len({x.original for x in PARTS.values()}), 3)
        self.assertEqual(len({x.output for x in PARTS.values()}), 3)
        self.assertTrue(all(len(x.original_sha256) == 64 for x in PARTS.values()))
        self.assertTrue(all(x.output.endswith(".mp4") for x in PARTS.values()))
        self.assertTrue(all(x.original != x.output for x in PARTS.values()))

    def test_badge_is_square_safe_upper_left_and_part_specific(self):
        for part in PARTS.values():
            command = _filters(part)
            self.assertIn("SENDAI RECAP", command)
            self.assertIn(f"PART {part.index} / 6", command)
            self.assertIn("x=26:y=22", command)
            self.assertIn("x=42:y=82", command)
            self.assertIn("eq=contrast=", command)

    def test_no_arbitrary_ffmpeg_file_name_from_caller(self):
        with tempfile.TemporaryDirectory() as directory:
            for value in (-1, 0, 4, "../other.mp4", 1.0, True, None):
                with self.subTest(value=value):
                    with self.assertRaises(ValueError):
                        render_recap_retention_fix(value, Path(directory))

    def test_missing_original_fails_without_output(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(FileNotFoundError):
                render_recap_retention_fix(1, Path(directory))
            self.assertEqual(list(Path(directory).iterdir()), [])

    def test_original_sha_mismatch_fails_before_render(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / PARTS[1].original).write_bytes(b"wrong")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                render_recap_retention_fix(1, root)
            self.assertFalse((root / PARTS[1].output).exists())

    def test_white_brand_replaces_dark_background_and_keeps_audio(self):
        self.assertEqual(set(BRANDED_PARTS), {1, 2, 3})
        self.assertEqual(len({p.output for p in BRANDED_PARTS.values()}), 3)
        for number, part in BRANDED_PARTS.items():
            self.assertEqual(part.original, PARTS[number].original)
            self.assertEqual(part.original_sha256, PARTS[number].original_sha256)
            self.assertNotEqual(part.output, PARTS[number].output)
            command = _make_command(
                Path("/tmp/source.mp4"), Path("/tmp/output.mp4"),
                part, (), brand_ass=Path("/tmp/recap-identity.ass"),
            )
            vf = command[command.index("-vf") + 1]
            self.assertIn("ass=filename=", vf)
            self.assertNotIn("drawbox", vf)
            self.assertNotIn("text='PART", vf)
            self.assertEqual(command[command.index("-c:a") + 1], "copy")
        cmd = _make_command(
            Path("/tmp/source.mp4"), Path("/tmp/out.mp4"),
            BRANDED_PARTS[3],
            (Path("/tmp/a.png"), Path("/tmp/b.png"), Path("/tmp/c.png")),
            brand_ass=Path("/tmp/recap-identity.ass"),
        )
        graph = cmd[cmd.index("-filter_complex") + 1]
        self.assertIn("ass=filename=", graph)
        self.assertNotIn("drawbox", graph)
        self.assertEqual(graph.count("overlay="), 3)
        self.assertEqual(cmd[cmd.index("-c:a") + 1], "copy")
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(FileNotFoundError):
                render_recap_white_brand_finish(3, Path(folder))

    def test_part1_and_part2_audio_is_stream_copied(self):
        for index in (1, 2):
            command = _make_command(
                Path("/tmp/input.mp4"), Path("/tmp/review.mp4"),
                PARTS[index], (),
            )
            self.assertIn("-vf", command)
            self.assertIn("-c:a", command)
            self.assertEqual(command[command.index("-c:a") + 1], "copy")
            self.assertNotIn("-filter_complex", command)

    def test_part3_black_overlays_preserve_complete_source_audio(self):
        part = PARTS[3]
        stills = tuple(Path(f"/tmp/held-{i}.png") for i in (1, 2, 3))
        command = _make_command(
            Path("/tmp/input.mp4"), Path("/tmp/review.mp4"),
            part, stills,
        )
        fc = command[command.index("-filter_complex") + 1]
        self.assertEqual(fc.count("overlay="), 3)
        self.assertEqual(fc.count("shortest=1"), 3)
        for start, end, _ in PART3_BLACK_REPLACEMENTS:
            self.assertIn(f"between(t,{start},{end})", fc)
        self.assertNotIn("atrim", fc)
        self.assertNotIn("concat", fc)
        self.assertIn("0:a:0", command)
        self.assertEqual(command[command.index("-c:a") + 1], "copy")


if __name__ == "__main__":
    unittest.main()
