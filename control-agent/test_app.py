import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import app


class ContentControlAgentTest(unittest.TestCase):

    def test_parse_raw_json_command(self):
        parsed = app.parse_command(
            json.dumps(
                {
                    "version": 1,
                    "action": "episode.status",
                    "args": {
                        "sourceContentId": 89,
                    },
                }
            )
        )

        self.assertEqual(
            "episode.status",
            parsed["action"],
        )

    def test_parse_fenced_json_command(self):
        fence = chr(96) * 3
        body = (
            "Execute this command.\n\n"
            + fence
            + "json\n"
            + '{"version":1,"action":"episode.status",'
            + '"args":{"sourceContentId":89}}\n'
            + fence
        )

        parsed = app.parse_command(body)

        self.assertEqual(
            89,
            parsed["args"]["sourceContentId"],
        )

    def test_episode_preprocess_maps_to_whitelisted_endpoint(self):
        call = app.command_to_call(
            "episode.preprocess",
            {
                "sourceContentId": 89,
            },
        )

        self.assertEqual("POST", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/anime-source-content/89/preprocess"
            )
        )

    def test_unknown_action_is_rejected(self):
        with self.assertRaises(ValueError):
            app.command_to_call(
                "shell.exec",
                {
                    "command": "rm -rf /",
                },
            )

    def test_mutating_command_cache_is_durable(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            database = Path(temp_dir) / "state.db"

            with patch.object(
                app,
                "STATE_DB",
                database,
            ):
                connection = app.init_state()
                result = {
                    "status": "ok",
                }
                app.save_state(
                    connection,
                    "test-key",
                    123,
                    "episode.preprocess",
                    "COMPLETED",
                    result,
                )

                cached = app.cached_result(
                    connection,
                    "test-key",
                )

        self.assertEqual(
            result,
            cached,
        )

    def test_processing_state_is_visible_for_safe_no_replay(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            database = Path(temp_dir) / "state.db"

            with patch.object(
                app,
                "STATE_DB",
                database,
            ):
                connection = app.init_state()
                app.save_state(
                    connection,
                    "processing-key",
                    321,
                    "media.render-repo-file",
                    "PROCESSING",
                    None,
                )

                state = app.state_for_key(
                    connection,
                    "processing-key",
                )

        self.assertEqual(
            ("PROCESSING", None),
            state,
        )

    @patch("app.repo_file_json")
    def test_render_repo_file_fetches_payload(
        self,
        repo_file_json,
    ):
        repo_file_json.return_value = {
            "outputName": "test.mp4",
            "scenes": [],
        }

        call = app.command_to_call(
            "media.render-repo-file",
            {
                "repoFile": (
                    "media-worker/examples/test.json"
                ),
                "ref": "feature/test",
            },
        )

        repo_file_json.assert_called_once_with(
            "media-worker/examples/test.json",
            "feature/test",
        )
        self.assertEqual("POST", call.method)
        self.assertEqual(
            {
                "outputName": "test.mp4",
                "scenes": [],
            },
            call.body,
        )


if __name__ == "__main__":
    unittest.main()
