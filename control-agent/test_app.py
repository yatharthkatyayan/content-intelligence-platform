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

    def test_local_media_search_is_scoped_to_media_root(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            nested = root / "JJK"
            nested.mkdir(parents=True)
            target = nested / "Jujutsu Kaisen - S02E05.mkv"
            target.write_bytes(b"test")
            (root / "notes.txt").write_text(
                "ignore",
                encoding="utf-8",
            )

            with patch.object(
                app,
                "LOCAL_MEDIA_ROOT",
                root.resolve(),
            ):
                result = app.search_local_media(
                    {
                        "query": "S02E05",
                    }
                )

        self.assertEqual(1, result["count"])
        self.assertEqual(
            "JJK/Jujutsu Kaisen - S02E05.mkv",
            result["matches"][0]["relativePath"],
        )

    def test_local_media_inspect_maps_to_media_worker(self):
        call = app.command_to_call(
            "local-media.inspect",
            {
                "relativePath": "JJK/episode.mkv",
            },
        )

        self.assertEqual("POST", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/media/local-episode/inspect"
            )
        )
        self.assertEqual(
            {
                "relativePath": "JJK/episode.mkv",
            },
            call.body,
        )

    @patch("app.gridshare_request")
    def test_gridshare_gpus_uses_live_marketplace_endpoint(
        self,
        gridshare_request,
    ):
        gridshare_request.return_value = {
            "httpStatus": 200,
            "body": [],
        }

        result = app.execute_gridshare_action(
            "gridshare.gpus",
            {
                "minVramGb": 16,
                "availableOnly": True,
            },
        )

        self.assertEqual(200, result["httpStatus"])
        gridshare_request.assert_called_once_with(
            "GET",
            "/nodes/marketplace",
            query={
                "available_only": "true",
                "min_vram_gb": 16.0,
            },
        )

    @patch("app.gridshare_request")
    def test_gridshare_launch_is_constrained(
        self,
        gridshare_request,
    ):
        gridshare_request.return_value = {
            "httpStatus": 200,
            "body": {
                "id": "inst-test",
            },
        }

        result = app.execute_gridshare_action(
            "gridshare.instance.launch",
            {
                "nodeId": "node-test",
                "diskGb": 50,
                "image": "gridshare/pytorch:latest",
                "exposedPorts": [8090],
                "env": {
                    "WHISPERX_MODEL": "large-v3",
                    "WHISPERX_BATCH_SIZE": "8",
                },
            },
        )

        self.assertEqual(200, result["httpStatus"])
        gridshare_request.assert_called_once()
        method, path, payload = (
            gridshare_request.call_args.args
        )
        self.assertEqual("POST", method)
        self.assertEqual("/v1/instances/", path)
        self.assertEqual(1, payload["gpu_count"])
        self.assertEqual("node-test", payload["node_id"])
        self.assertEqual(50, payload["disk_gb"])
        self.assertEqual("ondemand", payload["job_type"])

    @patch("app.gridshare_request")
    def test_gridshare_launch_allows_official_pytorch_image(
        self,
        gridshare_request,
    ):
        gridshare_request.return_value = {
            "httpStatus": 200,
            "body": {"id": "inst-pytorch"},
        }

        result = app.execute_gridshare_action(
            "gridshare.instance.launch",
            {
                "nodeId": "node-pytorch",
                "diskGb": 50,
                "image": (
                    "pytorch/pytorch:"
                    "2.8.0-cuda12.8-cudnn9-runtime"
                ),
                "exposedPorts": [8090],
            },
        )

        self.assertEqual(200, result["httpStatus"])
        _, _, payload = gridshare_request.call_args.args
        self.assertEqual(
            (
                "pytorch/pytorch:"
                "2.8.0-cuda12.8-cudnn9-runtime"
            ),
            payload["image"],
        )

    @patch("app.gridshare_request")
    def test_gridshare_launch_rejects_unapproved_image(
        self,
        gridshare_request,
    ):
        with self.assertRaises(ValueError):
            app.execute_gridshare_action(
                "gridshare.instance.launch",
                {
                    "nodeId": "node-bad",
                    "image": "unknown.registry/bad:latest",
                },
            )

        gridshare_request.assert_not_called()

    @patch("app.gridshare_request")
    def test_gridshare_status_uses_sdk_endpoint(
        self,
        gridshare_request,
    ):
        gridshare_request.return_value = {
            "httpStatus": 200,
            "body": {"id": "inst_123"},
        }

        app.execute_gridshare_action(
            "gridshare.instance.status",
            {
                "instanceId": "inst_123",
            },
        )

        gridshare_request.assert_called_once_with(
            "GET",
            "/instances/inst_123",
        )

    @patch("app.gridshare_request")
    def test_gridshare_stop_maps_to_single_instance(
        self,
        gridshare_request,
    ):
        gridshare_request.return_value = {
            "httpStatus": 200,
            "body": {},
        }

        app.execute_gridshare_action(
            "gridshare.instance.stop",
            {
                "instanceId": "inst_123",
            },
        )

        gridshare_request.assert_called_once_with(
            "POST",
            "/instances/inst_123/stop",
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
