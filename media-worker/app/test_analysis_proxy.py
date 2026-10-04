import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app import analysis_proxy


class AnalysisProxyTests(unittest.TestCase):

    def test_config_fingerprint_is_stable(self):
        first = analysis_proxy._proxy_config_fingerprint()
        second = analysis_proxy._proxy_config_fingerprint()
        self.assertEqual(first, second)
        self.assertEqual(64, len(first))

    def test_proxy_preserves_selected_dub_audio_bitstream(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            episode_path = Path(temp_dir) / "episode.mkv"
            episode_path.write_bytes(b"source")
            proxy_path = Path(temp_dir) / "proxy.mp4"

            def fake_run(command, label):
                self.assertEqual("CREATE ANIME ANALYSIS PROXY", label)
                self.assertEqual("copy", command[command.index("-c:a") + 1])
                self.assertNotIn("-b:a", command)
                self.assertNotIn("-ac", command)
                Path(command[-1]).write_bytes(b"proxy")

            with patch.object(
                analysis_proxy,
                "run_command",
                side_effect=fake_run,
            ), patch.object(
                analysis_proxy,
                "_probe_proxy",
                return_value=(
                    1440.0,
                    854,
                    analysis_proxy.ANALYSIS_PROXY_HEIGHT,
                ),
            ):
                analysis_proxy._prepare_analysis_proxy(
                    episode_path,
                    proxy_path,
                    1,
                    1440.0,
                )

            self.assertTrue(proxy_path.exists())

    def test_reuses_valid_existing_proxy(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            proxy_path = Path(temp_dir) / "proxy.mp4"
            proxy_path.write_bytes(b"proxy")
            with patch.object(
                analysis_proxy,
                "_probe_proxy",
                return_value=(1440.2, 854, analysis_proxy.ANALYSIS_PROXY_HEIGHT),
            ):
                self.assertTrue(
                    analysis_proxy._proxy_is_reusable(proxy_path, 1440.0)
                )

    def test_rejects_existing_proxy_with_wrong_duration(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            proxy_path = Path(temp_dir) / "proxy.mp4"
            proxy_path.write_bytes(b"proxy")
            with patch.object(
                analysis_proxy,
                "_probe_proxy",
                return_value=(1435.0, 854, analysis_proxy.ANALYSIS_PROXY_HEIGHT),
            ):
                self.assertFalse(
                    analysis_proxy._proxy_is_reusable(proxy_path, 1440.0)
                )


if __name__ == "__main__":
    unittest.main()

