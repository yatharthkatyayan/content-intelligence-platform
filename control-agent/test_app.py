import json
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

import app


ORIGINAL_DERIVED_SSH_PUBLIC_KEY = app.derived_ssh_public_key


class ContentControlAgentTest(unittest.TestCase):

    def setUp(self):
        self._derived_key_patcher = patch.object(
            app,
            "derived_ssh_public_key",
            return_value="ssh-ed25519 AAAATESTKEY",
        )
        self._derived_key_patcher.start()
        self.addCleanup(self._derived_key_patcher.stop)

    def test_gridshare_automation_keypair_is_generated_in_state(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            state_db = root / "state" / "control-agent.db"

            def fake_keygen(command):
                private_path = Path(
                    command[command.index("-f") + 1]
                )
                private_path.parent.mkdir(
                    parents=True,
                    exist_ok=True,
                )
                private_path.write_text(
                    "private-key",
                    encoding="utf-8",
                )
                Path(str(private_path) + ".pub").write_text(
                    "ssh-ed25519 AAAATESTKEY content-platform-gridshare\n",
                    encoding="utf-8",
                )
                return {
                    "command": "ssh-keygen",
                    "returnCode": 0,
                    "stdout": "",
                    "stderr": "",
                }

            with (
                patch.object(app, "STATE_DB", state_db),
                patch.object(
                    app,
                    "run_local_command",
                    side_effect=fake_keygen,
                ) as run_mock,
            ):
                private_key, public_key = (
                    app.ensure_gridshare_ssh_keypair()
                )

            self.assertEqual(
                root / "state" / "gridshare_automation_id_ed25519",
                private_key,
            )
            self.assertEqual(
                Path(str(private_key) + ".pub"),
                public_key,
            )
            self.assertEqual(
                0o600,
                private_key.stat().st_mode & 0o777,
            )
            self.assertEqual(
                0o644,
                public_key.stat().st_mode & 0o777,
            )
            self.assertEqual(1, run_mock.call_count)

    def test_derived_ssh_public_key_reads_automation_public_key(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            private_key = root / "gridshare_automation_id_ed25519"
            public_key = Path(str(private_key) + ".pub")
            private_key.write_text("private-key", encoding="utf-8")
            public_key.write_text(
                "ssh-ed25519 AAAATESTKEY content-platform-gridshare\n",
                encoding="utf-8",
            )

            with patch.object(
                app,
                "ensure_gridshare_ssh_keypair",
                return_value=(private_key, public_key),
            ):
                resolved = ORIGINAL_DERIVED_SSH_PUBLIC_KEY()

        self.assertEqual(
            "ssh-ed25519 AAAATESTKEY content-platform-gridshare",
            resolved,
        )

    def test_gridshare_known_hosts_is_scoped_per_instance(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            state_db = root / "state" / "control-agent.db"

            with patch.object(app, "STATE_DB", state_db):
                first = app.gridshare_known_hosts_path(
                    {"id": "instance-one"}
                )
                second = app.gridshare_known_hosts_path(
                    {"id": "instance-two"}
                )

            self.assertNotEqual(first, second)
            self.assertEqual(root / "state", first.parent)
            self.assertEqual(root / "state", second.parent)
            self.assertIn("instance-one", first.name)
            self.assertIn("instance-two", second.name)

    def test_gridshare_ssh_and_scp_share_instance_known_hosts(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            state_db = root / "state" / "control-agent.db"
            key_path = root / "gridshare-key"

            with (
                patch.object(app, "STATE_DB", state_db),
                patch.object(
                    app,
                    "prepared_ssh_key_path",
                    return_value=key_path,
                ),
                patch.object(
                    app,
                    "gridshare_ssh_target",
                    return_value=("relay.example", 2222, "root"),
                ),
            ):
                ssh_args, ssh_target = app.ssh_base_args(
                    {"id": "instance-one"}
                )
                scp_args, scp_target = app.scp_base_args(
                    {"id": "instance-one"}
                )

            expected = (
                root
                / "state"
                / "gridshare_known_hosts_instance-one"
            ).resolve()
            expected_option = f"UserKnownHostsFile={expected}"

            self.assertIn(expected_option, ssh_args)
            self.assertIn(expected_option, scp_args)
            self.assertEqual("root@relay.example", ssh_target)
            self.assertEqual("root@relay.example", scp_target)

    def test_gridshare_observable_job_paths_are_scoped(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            state_db = root / "state" / "control-agent.db"

            with patch.object(app, "STATE_DB", state_db):
                bootstrap = app.gridshare_job_paths(
                    "instance-one",
                    "bootstrap",
                )
                benchmark = app.gridshare_job_paths(
                    "instance-one",
                    "benchmark",
                    "episode.mkv",
                )

            expected_root = root / "state" / "gridshare-jobs"
            self.assertEqual(
                expected_root,
                bootstrap["root"].parent,
            )
            self.assertEqual(
                expected_root,
                benchmark["root"].parent,
            )
            self.assertNotEqual(
                bootstrap["root"],
                benchmark["root"],
            )

    def test_gridshare_job_stage_inference(self):
        self.assertEqual(
            "PYTHON_DEPENDENCIES",
            app._infer_gridshare_job_stage(
                "bootstrap",
                "Downloading torch-2.8.0.whl",
            ),
        )
        self.assertEqual(
            "CUDA_STACK_VERIFY",
            app._infer_gridshare_job_stage(
                "bootstrap",
                "[GRIDSHARE-BOOTSTRAP] verifying Python stack",
            ),
        )
        self.assertEqual(
            "WHISPERX",
            app._infer_gridshare_job_stage(
                "benchmark",
                "[GPU-BENCHMARK] inspect completed in 0.25s",
            ),
        )
        self.assertEqual(
            "ANALYSIS_PROXY",
            app._infer_gridshare_job_stage(
                "benchmark",
                "[GPU-BENCHMARK] whisperx completed in 8.1s",
            ),
        )

    @patch("app.start_gridshare_background_job")
    @patch("app.ssh_base_args")
    @patch("app.wait_for_gridshare_running")
    def test_benchmark_start_carries_automatic_finalization_context(
        self,
        wait_for_gridshare_running,
        ssh_base_args,
        start_gridshare_background_job,
    ):
        wait_for_gridshare_running.return_value = {
            "status": "running",
            "node_id": "node-1",
        }
        ssh_base_args.return_value = (
            ["ssh", "-p", "1234"],
            "root@relay.gridshare.in",
        )
        start_gridshare_background_job.return_value = {
            "status": "RUNNING",
        }

        result = app.execute_gridshare_action(
            "gridshare.worker.benchmark-start",
            {
                "instanceId": "instance-1",
                "remoteRelativePath": "proxy.mp4",
                "sourceContentId": 95,
                "sourceRelativePath": "JJK/S03E09.mkv",
                "artifactKey": "s03e09",
                "_taskNotificationId": "task-1",
            },
        )

        self.assertEqual(202, result["httpStatus"])
        kwargs = start_gridshare_background_job.call_args.kwargs
        self.assertEqual(
            "gridshare.worker.benchmark-start",
            kwargs["notification_action"],
        )
        self.assertEqual("task-1", kwargs["notification_task_id"])
        self.assertEqual(
            {
                "artifactKey": "s03e09",
                "sourceContentId": 95,
                "sourceRelativePath": "JJK/S03E09.mkv",
            },
            kwargs["finalization"],
        )

    def test_gridshare_observable_status_actions_are_read_only(self):
        self.assertIn(
            "gridshare.worker.bootstrap-start",
            app.MUTATING_ACTIONS,
        )
        self.assertIn(
            "gridshare.worker.benchmark-start",
            app.MUTATING_ACTIONS,
        )
        self.assertNotIn(
            "gridshare.worker.bootstrap-status",
            app.MUTATING_ACTIONS,
        )
        self.assertNotIn(
            "gridshare.worker.benchmark-status",
            app.MUTATING_ACTIONS,
        )

    @patch("app.execute_gridshare_action")
    def test_gpu_audio_finalization_fetches_imports_and_reports_stopped(
        self,
        execute_gridshare_action,
    ):
        execute_gridshare_action.side_effect = [
            {
                "httpStatus": 200,
                "body": {
                    "status": "ARTIFACTS_VERIFIED_LOCALLY",
                    "stopAfterFetch": True,
                },
            },
            {
                "httpStatus": 200,
                "body": {
                    "status": "IMPORTED_TO_LOCAL_PIPELINE",
                },
            },
        ]

        result = app.finalize_gridshare_audio_preprocessing(
            instance_id="instance-1",
            artifact_key="artifact-1",
            source_content_id=95,
            source_relative_path="JJK/S03E09.mkv",
            remote_relative_path="proxy.mp4",
        )

        self.assertTrue(result["gpuStopped"])
        self.assertEqual(
            "gridshare.worker.fetch-artifacts",
            execute_gridshare_action.call_args_list[0].args[0],
        )
        self.assertEqual(
            "gridshare.worker.import-artifacts",
            execute_gridshare_action.call_args_list[1].args[0],
        )

    @patch("app.time.sleep")
    @patch("app.gridshare_request")
    def test_gpu_stop_retries_transient_provider_failure(
        self,
        gridshare_request,
        sleep,
    ):
        gridshare_request.side_effect = [
            RuntimeError("temporary provider failure"),
            {"httpStatus": 200, "body": {"status": "stopped"}},
        ]

        result = app.stop_gridshare_instance_with_retries("instance-1")

        self.assertEqual(2, gridshare_request.call_count)
        sleep.assert_called_once_with(1)
        self.assertEqual(200, result["httpStatus"])

    def test_observable_gpu_start_actions_own_terminal_notifications(self):
        self.assertIn(
            "gridshare.worker.bootstrap-start",
            app.ASYNC_GRIDSHARE_ACTIONS,
        )
        self.assertIn(
            "gridshare.worker.benchmark-start",
            app.ASYNC_GRIDSHARE_ACTIONS,
        )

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

    def test_local_whisperx_cpu_probe_is_bounded_and_provider_explicit(self):
        args = {
            "relativePath": "JJK/S03E09.mkv",
            "startTimeSeconds": 1070.0,
            "endTimeSeconds": 1085.0,
            "localWhisperxOnly": True,
            "modelOverride": "medium.en",
        }
        call = app.command_to_call("local-media.dub-transcript-window", args)
        self.assertTrue(call.body["localWhisperxOnly"])
        self.assertEqual("medium.en", call.body["modelOverride"])
        with self.assertRaises(ValueError):
            app.command_to_call(
                "local-media.dub-transcript-window",
                {**args, "endTimeSeconds": 1110.0},
            )
        with self.assertRaises(ValueError):
            app.command_to_call(
                "local-media.dub-transcript-window",
                {**args, "modelOverride": "large-v3-unsafe"},
            )

        key = app.command_to_call(
            "local-media.dub-transcript-cache-key",
            {"relativePath": "JJK/S03E09.mkv"},
        )
        self.assertEqual("POST", key.method)
        self.assertTrue(key.url.endswith("/dub-transcript/cache-key"))

    def test_local_media_dub_transcript_window_maps_to_media_worker(self):
        call = app.command_to_call(
            "local-media.dub-transcript-window",
            {
                "relativePath": "JJK/episode.mkv",
                "startTimeSeconds": 240.0,
                "endTimeSeconds": 300.0,
                "language": "en",
            },
        )

        self.assertEqual("POST", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/media/local-episode/dub-transcript/window"
            )
        )
        self.assertEqual(
            {
                "relativePath": "JJK/episode.mkv",
                "language": "en",
                "startTimeSeconds": 240.0,
                "endTimeSeconds": 300.0,
            },
            call.body,
        )

    def test_groq_window_context_prompt_has_bounded_contract(self):
        args = {
            "relativePath": "JJK/S02E02.mkv",
            "startTimeSeconds": 994.0,
            "endTimeSeconds": 1007.0,
            "language": "en",
            "contextPrompt": "Riko Amanai, Satoru Gojo, school classmates, teacher.",
        }
        call = app.command_to_call("local-media.dub-transcript-window", args)
        self.assertEqual(args["contextPrompt"], call.body["contextPrompt"])
        invalid_cases = (
            {**args, "contextPrompt": " "},
            {**args, "contextPrompt": "a" * 481},
            {**args, "localWhisperxOnly": True},
            {**args, "endTimeSeconds": 1025.0},
            {**args, "language": "ja"},
        )
        for invalid in invalid_cases:
            with self.assertRaises(ValueError):
                app.command_to_call("local-media.dub-transcript-window", invalid)

    def test_local_media_visual_context_maps_to_media_worker(self):
        call = app.command_to_call(
            "local-media.visual-context",
            {
                "relativePath": "JJK/episode.mkv",
                "startTimeSeconds": 10.5,
                "endTimeSeconds": 16.0,
                "maxSamples": 6,
            },
        )

        self.assertEqual("POST", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/media/local-episode/visual-context"
            )
        )
        self.assertEqual(
            {
                "relativePath": "JJK/episode.mkv",
                "startTimeSeconds": 10.5,
                "endTimeSeconds": 16.0,
                "maxSamples": 6,
            },
            call.body,
        )

    def test_local_media_shot_analysis_maps_to_media_worker(self):
        scenes = [
            {
                "sceneOrder": 4,
                "startTimeSeconds": 20.0,
                "endTimeSeconds": 25.0,
            }
        ]
        call = app.command_to_call(
            "local-media.shot-analysis",
            {
                "relativePath": "JJK/episode.mkv",
                "scenes": scenes,
            },
        )

        self.assertEqual("POST", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/media/local-episode/shot-analysis"
            )
        )
        self.assertEqual(
            {
                "relativePath": "JJK/episode.mkv",
                "scenes": scenes,
            },
            call.body,
        )

    def test_review_frames_accepts_finish_benchmark_artifact_type(self):
        call = app.command_to_call(
            "review.frames",
            {
                "artifactType": "FINISH_BENCHMARK",
                "artifactId": "run-1/cas018/hook.mp4",
                "startTimeSeconds": 0.0,
                "endTimeSeconds": 2.0,
                "maxSamples": 2,
            },
        )

        self.assertEqual("POST", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/media/review/frames"
            )
        )
        self.assertEqual(
            "FINISH_BENCHMARK",
            call.body["artifactType"],
        )

    def test_review_frames_accepts_finish_master_artifact_type(self):
        call = app.command_to_call(
            "review.frames",
            {
                "artifactType": "FINISH_MASTER",
                "artifactId": "source94-4k-cas018.mp4",
                "startTimeSeconds": 0.0,
                "endTimeSeconds": 5.0,
                "maxSamples": 2,
            },
        )

        self.assertEqual("POST", call.method)
        self.assertEqual(
            "FINISH_MASTER",
            call.body["artifactType"],
        )

    def test_review_audio_transcript_maps_to_analysis_proxy_audio_endpoint(self):
        call = app.command_to_call(
            "review.audio-transcript",
            {
                "artifactType": "ANALYSIS_PROXY",
                "artifactId": "anime-analysis-source.mp4",
                "startTimeSeconds": 10.0,
                "endTimeSeconds": 25.0,
                "verificationModel": "large-v3",
            },
        )

        self.assertEqual("POST", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/media/review/audio-transcript"
            )
        )
        self.assertEqual(
            {
                "artifactType": "ANALYSIS_PROXY",
                "artifactId": "anime-analysis-source.mp4",
                "startTimeSeconds": 10.0,
                "endTimeSeconds": 25.0,
                "language": "en",
                "verificationModel": "large-v3",
            },
            call.body,
        )

    def test_generated_video_access_ensure_maps_to_guarded_admin_api(self):
        call = app.command_to_call(
            "media.generated-video-access-ensure",
            {
                "outputFileName": "phase5d.mp4",
                "durationSeconds": 34,
            },
        )

        self.assertEqual("POST", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/admin/anime/generated-videos/rendered-access"
            )
        )
        self.assertEqual(
            {
                "outputFileName": "phase5d.mp4",
                "durationSeconds": 34,
            },
            call.body,
        )
        self.assertIn(
            "media.generated-video-access-ensure",
            app.MUTATING_ACTIONS,
        )

    def test_media_rendered_access_maps_to_admin_api(self):
        call = app.command_to_call(
            "media.rendered-access",
            {
                "mediaJobId": 28,
            },
        )

        self.assertEqual("GET", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/admin/anime/media-jobs/28/rendered-access"
            )
        )
        self.assertIsNone(call.body)

    def test_media_rendered_access_ensure_maps_to_admin_api(self):
        call = app.command_to_call(
            "media.rendered-access-ensure",
            {
                "mediaJobId": 28,
            },
        )

        self.assertEqual("POST", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/admin/anime/media-jobs/28/rendered-access"
            )
        )
        self.assertEqual({}, call.body)

    def test_media_notification_test_maps_to_admin_api(self):
        call = app.command_to_call(
            "media.notification-test",
            {
                "mediaJobId": 28,
            },
        )

        self.assertEqual("POST", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/admin/anime/media-jobs/28/notifications/test"
            )
        )
        self.assertEqual({}, call.body)

    @patch("app.time.sleep")
    @patch("app.endpoint_request")
    def test_platform_notification_retries_transient_callback_failures(
        self,
        endpoint_request,
        sleep,
    ):
        endpoint_request.side_effect = [
            RuntimeError("spring temporarily unavailable"),
            {"httpStatus": 201, "body": {"id": 1}},
        ]

        app._send_platform_notification(
            {
                "notificationKind": "TASK",
                "sourceSystem": "control-agent",
                "taskId": "gpu-test",
                "taskType": "gridshare.instance.launch",
                "taskStatus": "STARTED",
            }
        )

        self.assertEqual(2, endpoint_request.call_count)
        sleep.assert_called_once_with(1)

    @patch("app.endpoint_request")
    @patch.object(app.CONTROL_NOTIFICATION_EXECUTOR, "submit")
    def test_platform_notification_enqueue_is_non_blocking(
        self,
        submit,
        endpoint_request,
    ):
        app.post_platform_notification(
            {
                "notificationKind": "TASK",
                "sourceSystem": "control-agent",
                "taskId": "task-1",
                "taskType": "gridshare.worker.benchmark-start",
                "taskStatus": "STARTED",
            }
        )

        submit.assert_called_once()
        endpoint_request.assert_not_called()

    def test_priority_side_channel_keeps_stop_status_and_update_responsive(self):
        for action in (
            "notification.send",
            "media.notification-test",
            "gridshare.instance.stop",
            "gridshare.instance.status",
            "gridshare.worker.benchmark-status",
            "episode.status",
            "control-agent.update",
            "control-agent.update-status",
            "notification.status",
            "notification.event",
        ):
            self.assertIn(
                action,
                app.PRIORITY_SIDE_CHANNEL_ACTIONS,
            )

    def test_notification_actions_use_dedicated_side_channel(self):
        self.assertIn(
            "notification.send",
            app.NOTIFICATION_SIDE_CHANNEL_ACTIONS,
        )
        self.assertIn(
            "media.notification-test",
            app.NOTIFICATION_SIDE_CHANNEL_ACTIONS,
        )

        issue = {
            "body": json.dumps(
                {
                    "version": 1,
                    "action": "notification.send",
                    "idempotencyKey": "notify-1",
                    "args": {
                        "kind": "INFO",
                        "title": "Update",
                        "message": "Ready",
                    },
                }
            )
        }
        self.assertEqual(
            "notification.send",
            app.control_issue_action(issue),
        )

    def test_notification_send_maps_to_platform_outbox(self):
        call = app.command_to_call(
            "notification.send",
            {
                "kind": "APPROVAL_REQUIRED",
                "title": "🟠 Approval needed",
                "message": "Review Short idea #12",
            },
        )

        self.assertEqual("POST", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/notifications/events"
            )
        )
        self.assertEqual(
            "APPROVAL_REQUIRED",
            call.body["notificationKind"],
        )
        self.assertEqual(
            "chatgpt-control-agent",
            call.body["sourceSystem"],
        )
        self.assertEqual(
            "Review Short idea #12",
            call.body["message"],
        )

    def test_notification_status_maps_to_outbox_health(self):
        call = app.command_to_call(
            "notification.status",
            {},
        )

        self.assertEqual("GET", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/notifications/status"
            )
        )
        self.assertIsNone(call.body)

    def test_notification_event_maps_to_delivery_status(self):
        call = app.command_to_call(
            "notification.event",
            {
                "eventId": 397,
            },
        )

        self.assertEqual("GET", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/notifications/events/397"
            )
        )
        self.assertIsNone(call.body)

    @patch("app.endpoint_request")
    def test_priority_http_action_uses_short_timeout(
        self,
        endpoint_request,
    ):
        endpoint_request.return_value = {
            "httpStatus": 200,
            "body": {},
        }

        app.execute_action(
            "notification.status",
            {},
        )

        self.assertEqual(1, endpoint_request.call_count)
        self.assertEqual(
            app.PRIORITY_REQUEST_TIMEOUT_SECONDS,
            endpoint_request.call_args.kwargs["timeout_seconds"],
        )

    def test_media_job_maps_to_admin_api(self):
        call = app.command_to_call(
            "media.job",
            {
                "mediaJobId": 501,
            },
        )

        self.assertEqual("GET", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/admin/anime/media-jobs/501"
            )
        )
        self.assertIsNone(call.body)

    def test_media_jobs_maps_filters_to_admin_api(self):
        call = app.command_to_call(
            "media.jobs",
            {
                "status": "failed",
                "sourceContentId": 86,
            },
        )

        self.assertEqual("GET", call.method)
        self.assertIn(
            "/api/v1/admin/anime/media-jobs?",
            call.url,
        )
        self.assertIn("status=FAILED", call.url)
        self.assertIn("sourceContentId=86", call.url)
        self.assertIsNone(call.body)

    def test_review_artifacts_maps_to_media_worker(self):
        call = app.command_to_call(
            "review.artifacts",
            {
                "artifactType": "ANALYSIS_PROXY",
                "limit": 25,
            },
        )

        self.assertEqual("POST", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/media/review/artifacts"
            )
        )
        self.assertEqual(
            {
                "artifactType": "ANALYSIS_PROXY",
                "limit": 25,
            },
            call.body,
        )

    def test_asr_memory_diagnostics_is_no_args_read_only(self):
        call = app.command_to_call("review.asr-runtime-diagnostics", {})
        self.assertEqual(call.method, "GET")
        self.assertTrue(
            call.url.endswith("/api/v1/media/review/asr-runtime-diagnostics")
        )
        self.assertIsNone(call.body)
        self.assertNotIn(
            "review.asr-runtime-diagnostics", app.MUTATING_ACTIONS
        )
        self.assertNotIn(
            "review.asr-runtime-diagnostics", app.NEXT_SHORT_START_GUARDED_ACTIONS
        )
        for args in ({"cmd": "docker logs"}, {"path": "/etc/shadow"}):
            with self.assertRaises(ValueError):
                app.command_to_call("review.asr-runtime-diagnostics", args)

    def test_review_metadata_maps_to_media_worker(self):
        call = app.command_to_call(
            "review.metadata",
            {
                "artifactType": "ANALYSIS_PROXY",
                "artifactId": "anime-analysis-test-v1.mp4",
            },
        )

        self.assertEqual("POST", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/media/review/metadata"
            )
        )
        self.assertEqual(
            {
                "artifactType": "ANALYSIS_PROXY",
                "artifactId": "anime-analysis-test-v1.mp4",
            },
            call.body,
        )

    def test_review_audio_packet_timing_only_allows_generated_video(self):
        call = app.command_to_call(
            "review.audio-packet-timing",
            {
                "artifactType": "GENERATED_VIDEO",
                "artifactId": "source95-exact-scene0.mp4",
            },
        )
        self.assertEqual("POST", call.method)
        self.assertTrue(call.url.endswith("/api/v1/media/review/audio-packet-timing"))
        self.assertEqual(
            {"artifactType": "GENERATED_VIDEO", "artifactId": "source95-exact-scene0.mp4"},
            call.body,
        )
        with self.assertRaises(ValueError):
            app.command_to_call(
                "review.audio-packet-timing",
                {"artifactType": "ANALYSIS_PROXY", "artifactId": "anime-analysis-a.mp4"},
            )

    def test_review_loudness_maps_to_media_worker(self):
        call = app.command_to_call(
            "review.loudness",
            {
                "artifactType": "GENERATED_VIDEO",
                "artifactId": "final-short.mp4",
            },
        )

        self.assertEqual("POST", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/media/review/loudness"
            )
        )
        self.assertEqual(
            {
                "artifactType": "GENERATED_VIDEO",
                "artifactId": "final-short.mp4",
            },
            call.body,
        )

    def test_review_mastering_preview_maps_to_media_worker(self):
        call = app.command_to_call(
            "review.mastering-preview",
            {
                "artifactType": "GENERATED_VIDEO",
                "artifactId": "final-short.mp4",
            },
        )

        self.assertEqual("POST", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/media/review/mastering-preview"
            )
        )
        self.assertEqual(
            {
                "artifactType": "GENERATED_VIDEO",
                "artifactId": "final-short.mp4",
            },
            call.body,
        )

        with self.assertRaises(ValueError):
            app.command_to_call(
                "review.mastering-preview",
                {
                    "artifactType": "ANALYSIS_PROXY",
                    "artifactId": "anime-analysis-test.mp4",
                },
            )

    def test_review_frames_maps_to_media_worker(self):
        call = app.command_to_call(
            "review.frames",
            {
                "artifactType": "ANALYSIS_PROXY",
                "artifactId": "anime-analysis-test-v1.mp4",
                "startTimeSeconds": 100.0,
                "endTimeSeconds": 110.0,
                "maxSamples": 6,
            },
        )

        self.assertEqual("POST", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/media/review/frames"
            )
        )
        self.assertEqual(
            {
                "artifactType": "ANALYSIS_PROXY",
                "artifactId": "anime-analysis-test-v1.mp4",
                "startTimeSeconds": 100.0,
                "endTimeSeconds": 110.0,
                "maxSamples": 6,
            },
            call.body,
        )

    def test_review_frames_allows_dense_sixty_sample_review(self):
        call = app.command_to_call(
            "review.frames",
            {
                "artifactType": "GENERATED_VIDEO",
                "artifactId": "final-short.mp4",
                "startTimeSeconds": 0.0,
                "endTimeSeconds": 90.0,
                "maxSamples": 60,
            },
        )

        self.assertEqual(60, call.body["maxSamples"])

        with self.assertRaises(ValueError):
            app.command_to_call(
                "review.frames",
                {
                    "artifactType": "GENERATED_VIDEO",
                    "artifactId": "final-short.mp4",
                    "startTimeSeconds": 0.0,
                    "endTimeSeconds": 90.0,
                    "maxSamples": 61,
                },
            )

    def test_review_frames_forwards_only_validated_optional_thumbnail_width(self):
        args = {
            "artifactType": "GENERATED_VIDEO",
            "artifactId": "source119-short.mp4",
            "startTimeSeconds": 13.0,
            "endTimeSeconds": 14.0,
            "maxSamples": 1,
            "maxWidth": 320,
        }
        request = app.command_to_call("review.frames", args)
        self.assertEqual(320, request.body["maxWidth"])
        for invalid in (239, 721, 320.5, True, "320"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                app.command_to_call("review.frames", {**args, "maxWidth": invalid})

    def test_review_shots_maps_to_media_worker(self):
        scenes = [
            {
                "sceneOrder": 2,
                "startTimeSeconds": 100.0,
                "endTimeSeconds": 106.0,
            }
        ]
        call = app.command_to_call(
            "review.shots",
            {
                "artifactType": "ANALYSIS_PROXY",
                "artifactId": "anime-analysis-test-v1.mp4",
                "scenes": scenes,
            },
        )

        self.assertEqual("POST", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/media/review/shots"
            )
        )
        self.assertEqual(
            {
                "artifactType": "ANALYSIS_PROXY",
                "artifactId": "anime-analysis-test-v1.mp4",
                "scenes": scenes,
            },
            call.body,
        )

    def test_review_actions_reject_unknown_artifact_type(self):
        with self.assertRaises(ValueError):
            app.command_to_call(
                "review.metadata",
                {
                    "artifactType": "ARBITRARY_FILE",
                    "artifactId": "secret.mp4",
                },
            )

    def test_control_agent_update_writes_explicit_request(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            request_path = root / "update-request.json"

            with (
                patch.object(app, "UPDATER_ROOT", root),
                patch.object(
                    app,
                    "UPDATER_REQUEST_PATH",
                    request_path,
                ),
            ):
                result = app.execute_action(
                    "control-agent.update",
                    {
                        "reason": "test update",
                    },
                )

            payload = json.loads(
                request_path.read_text(
                    encoding="utf-8",
                )
            )

        self.assertEqual(202, result["httpStatus"])
        self.assertEqual(
            "UPDATE_REQUESTED",
            result["body"]["status"],
        )
        self.assertEqual(
            "test update",
            payload["reason"],
        )

    def test_control_agent_listener_status_accepts_windows_utf8_bom(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            heartbeat = root / "listener-heartbeat.json"
            payload = json.dumps(
                {
                    "updatedAtEpoch": time.time(),
                    "pollSeconds": 2,
                    "status": "LISTENING",
                }
            )
            heartbeat.write_bytes(
                b"\xef\xbb\xbf" + payload.encode("utf-8")
            )

            with patch.object(
                app,
                "UPDATER_LISTENER_HEARTBEAT_PATH",
                heartbeat,
            ):
                result = app.execute_action(
                    "control-agent.listener-status",
                    {},
                )

        self.assertEqual(200, result["httpStatus"])
        self.assertEqual(
            "LISTENING",
            result["body"]["status"],
        )

    def test_control_agent_listener_status_reports_running(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            heartbeat = root / "listener-heartbeat.json"
            heartbeat.write_text(
                json.dumps(
                    {
                        "updatedAtEpoch": time.time(),
                        "pollSeconds": 2,
                        "status": "LISTENING",
                    }
                ),
                encoding="utf-8",
            )

            with patch.object(
                app,
                "UPDATER_LISTENER_HEARTBEAT_PATH",
                heartbeat,
            ):
                result = app.execute_action(
                    "control-agent.listener-status",
                    {},
                )

        self.assertEqual(200, result["httpStatus"])
        self.assertEqual(
            "LISTENING",
            result["body"]["status"],
        )

    def test_control_agent_listener_stop_writes_stop_request(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            stop_path = root / "listener-stop.request"

            with (
                patch.object(app, "UPDATER_ROOT", root),
                patch.object(
                    app,
                    "UPDATER_LISTENER_STOP_PATH",
                    stop_path,
                ),
                patch.object(
                    app,
                    "UPDATER_LISTENER_HEARTBEAT_PATH",
                    root / "listener-heartbeat.json",
                ),
            ):
                result = app.execute_action(
                    "control-agent.listener-stop",
                    {},
                )

            stop_exists = stop_path.exists()

        self.assertEqual(202, result["httpStatus"])
        self.assertTrue(stop_exists)
        self.assertEqual(
            "STOP_REQUESTED",
            result["body"]["status"],
        )

    def test_control_agent_update_status_reports_idle(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            deployed = root / "deployed-platform-stack.sha"
            deployed.write_text(
                "abc123\n",
                encoding="utf-8",
            )

            with (
                patch.object(app, "UPDATER_ROOT", root),
                patch.object(
                    app,
                    "UPDATER_REQUEST_PATH",
                    root / "update-request.json",
                ),
                patch.object(
                    app,
                    "UPDATER_DEPLOYED_SHA_PATH",
                    deployed,
                ),
                patch.object(
                    app,
                    "UPDATER_LOG_PATH",
                    root / "logs" / "updater.log",
                ),
            ):
                result = app.execute_action(
                    "control-agent.update-status",
                    {},
                )

        self.assertEqual(200, result["httpStatus"])
        self.assertEqual(
            "IDLE",
            result["body"]["status"],
        )
        self.assertEqual(
            "abc123",
            result["body"]["deployedSha"],
        )

    def test_local_media_full_dub_transcript_maps_to_worker(self):
        call = app.command_to_call(
            "local-media.dub-transcript-full",
            {
                "relativePath": "episode.mkv",
                "language": "en",
            },
        )

        self.assertEqual("POST", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/media/local-episode/dub-transcript"
            )
        )
        self.assertEqual(
            {
                "relativePath": "episode.mkv",
                "language": "en",
            },
            call.body,
        )

    def test_episode_transcript_window_cache_is_bounded_and_idempotent(self):
        call = app.command_to_call(
            "episode.transcript-window-cache",
            {
                "sourceContentId": 95,
                "startTimeSeconds": 870.0,
                "endTimeSeconds": 900.0,
            },
        )
        self.assertEqual("POST", call.method)
        self.assertIn(
            "/api/v1/anime-source-content/95/dub-transcript/cache?",
            call.url,
        )
        self.assertIn("startTimeSeconds=870.0", call.url)
        self.assertIn("endTimeSeconds=900.0", call.url)

    def test_episode_transcript_window_cache_rejects_bad_ranges(self):
        for start, end in [
            (-1, 4),
            (3, 3),
            (4, 2),
            (0, 181),
            ("nan", 10),
            (0, "inf"),
        ]:
            with self.subTest(start=start, end=end):
                with self.assertRaises(ValueError):
                    app.command_to_call(
                        "episode.transcript-window-cache",
                        {
                            "sourceContentId": 95,
                            "startTimeSeconds": start,
                            "endTimeSeconds": end,
                        },
                    )

    def test_episode_transcript_preprocess_maps_to_spring(self):
        call = app.command_to_call(
            "episode.transcript-preprocess",
            {
                "sourceContentId": 87,
            },
        )

        self.assertEqual("POST", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/anime-source-content/87/dub-transcript/preprocess"
            )
        )
        self.assertEqual({}, call.body)

    def test_youtube_auth_test_maps_to_spring(self):
        call = app.command_to_call(
            "youtube.auth-test",
            {},
        )

        self.assertEqual("GET", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/youtube/auth/test"
            )
        )

    def test_youtube_auth_url_maps_to_spring(self):
        call = app.command_to_call(
            "youtube.auth-url",
            {},
        )

        self.assertEqual("GET", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/youtube/oauth/start"
            )
        )

    def test_youtube_publication_auth_url_is_explicit(self):
        call = app.command_to_call(
            "youtube.auth-url",
            {"publication": True},
        )
        self.assertEqual("GET", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/youtube/oauth/start?publication=true"
            )
        )

    def test_youtube_publication_auth_url_rejects_non_boolean(self):
        with self.assertRaises(ValueError):
            app.command_to_call(
                "youtube.auth-url",
                {"publication": "true"},
            )

    def test_youtube_auth_scope_probe_returns_safe_spring_endpoint(self):
        call = app.command_to_call("youtube.auth-scopes", {})
        self.assertEqual("GET", call.method)
        self.assertTrue(
            call.url.endswith("/api/v1/youtube/oauth/granted-scopes")
        )

    def test_youtube_auth_revoke_maps_to_spring(self):
        call = app.command_to_call(
            "youtube.auth-revoke",
            {},
        )

        self.assertEqual("POST", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/youtube/oauth/revoke"
            )
        )
        self.assertEqual({}, call.body)

    def test_youtube_analytics_actions_map_to_spring(self):
        sync = app.command_to_call(
            "youtube.analytics.sync",
            {"backfill": True},
        )
        channel = app.command_to_call(
            "youtube.analytics.channel",
            {"days": 14},
        )
        videos = app.command_to_call(
            "youtube.analytics.videos",
            {"days": 30},
        )
        video = app.command_to_call(
            "youtube.analytics.video",
            {"videoId": "abc123", "days": 90},
        )
        retention = app.command_to_call(
            "youtube.analytics.retention",
            {"videoId": "abc123"},
        )
        traffic = app.command_to_call(
            "youtube.analytics.traffic-sources",
            {"videoId": "abc123"},
        )
        reach = app.command_to_call(
            "youtube.analytics.reach",
            {"videoId": "abc123", "days": 21},
        )

        self.assertEqual("POST", sync.method)
        self.assertIn(
            "/api/v1/youtube/analytics/sync?backfill=true",
            sync.url,
        )
        self.assertIn(
            "/api/v1/youtube/analytics/channel?days=14",
            channel.url,
        )
        self.assertIn(
            "/api/v1/youtube/analytics/videos?days=30",
            videos.url,
        )
        self.assertIn(
            "/api/v1/youtube/analytics/videos/abc123?days=90",
            video.url,
        )
        self.assertTrue(
            retention.url.endswith(
                "/api/v1/youtube/analytics/videos/abc123/retention"
            )
        )
        self.assertTrue(
            traffic.url.endswith(
                "/api/v1/youtube/analytics/videos/abc123/traffic-sources"
            )
        )
        self.assertTrue(
            reach.url.endswith(
                "/api/v1/youtube/analytics/videos/abc123/reach?days=21"
            )
        )

    def test_publication_queue_maps_to_spring(self):
        call = app.command_to_call(
            "publication.queue",
            {},
        )

        self.assertEqual("GET", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/publications/queue/unlisted"
            )
        )

    def test_publication_prepare_maps_payload(self):
        payload = {
            "title": "Gojo's Past Changed Everything",
            "description": "Anime Moment Lab review.",
            "tags": ["jujutsu kaisen", "gojo", "shorts"],
            "publishAt": "2026-10-04T15:30:00Z",
        }

        call = app.command_to_call(
            "publication.prepare",
            {
                "publicationId": 41,
                "payload": payload,
            },
        )

        self.assertEqual("POST", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/publications/41/prepare"
            )
        )
        self.assertEqual(payload, call.body)

    def test_publication_scheduling_recommendations_map_to_read_only_api(self):
        call = app.command_to_call(
            "publication.scheduling-recommendations",
            {"days": 28, "count": 3},
        )
        self.assertEqual("GET", call.method)
        self.assertTrue(call.url.endswith(
            "/api/v1/publications/scheduling/recommendations?days=28&count=3"
        ))
        self.assertIsNone(call.body)

    def test_publication_scheduling_recommendations_reject_invalid_count(self):
        with self.assertRaises(ValueError):
            app.command_to_call(
                "publication.scheduling-recommendations",
                {"days": 28, "count": 5},
            )

    def test_publication_review_metadata_maps_to_snippet_only(self):
        payload = {
            "title": "Naoya Thought Maki Was No Toji",
            "description": "Anime Moment Lab review.",
            "tags": ["JJK", "Maki Zenin"],
            "publishAt": None,
        }
        call = app.command_to_call(
            "publication.review-metadata",
            {"publicationId": 20, "payload": payload},
        )
        self.assertEqual("POST", call.method)
        self.assertTrue(call.url.endswith(
            "/api/v1/publications/20/review-metadata"
        ))
        self.assertEqual(payload, call.body)

    def test_publication_review_metadata_rejects_scheduling(self):
        with self.assertRaises(ValueError):
            app.command_to_call(
                "publication.review-metadata",
                {
                    "publicationId": 20,
                    "payload": {
                        "title": "Bad",
                        "publishAt": "2026-10-09T12:00:00Z",
                    },
                },
            )

    def test_review_schedule_uses_exact_publication_video_and_utc_time(self):
        call = app.command_to_call(
            "publication.schedule-review",
            {
                "publicationId": 20,
                "mediaJobId": 36,
                "youtubeVideoId": "B2XHz2aLbdE",
                "publishAt": "2026-10-08T18:15:00Z",
            },
        )
        self.assertEqual("POST", call.method)
        self.assertTrue(call.url.endswith("/api/v1/publications/20/schedule-review"))
        self.assertEqual("B2XHz2aLbdE", call.body["youtubeVideoId"])
        self.assertEqual("2026-10-08T18:15:00Z", call.body["publishAt"])

    def test_read_youtube_scheduling_state(self):
        call = app.command_to_call(
            "publication.youtube-schedule",
            {"publicationId": 20},
        )
        self.assertEqual("GET", call.method)
        self.assertTrue(call.url.endswith("/api/v1/publications/20/youtube-schedule"))

    def test_publication_approve_maps_to_spring(self):
        call = app.command_to_call(
            "publication.approve",
            {
                "publicationId": 41,
            },
        )

        self.assertEqual("POST", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/publications/41/approve"
            )
        )
        self.assertIsNone(call.body)

    def test_publication_create_media_job_maps_to_spring(self):
        call = app.command_to_call(
            "publication.create-media-job",
            {
                "mediaJobId": 88,
            },
        )

        self.assertEqual("POST", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/publications/media-jobs/88"
            )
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
    def test_gridshare_launch_best_gpu_selects_strongest_candidate(
        self,
        gridshare_request,
    ):
        inventory = [
            {
                "id": "node-5070",
                "is_available": True,
                "cuda_available": True,
                "gpu_name": "RTX 5070",
                "gpu_vram_gb": 11.9,
                "ram_total_gb": 15.5,
                "price_per_hour_inr": 30.0,
                "reliability_score": 2.5,
                "benchmark_tflops": 72.9,
            },
            {
                "id": "node-5070ti",
                "is_available": True,
                "cuda_available": True,
                "gpu_name": "RTX 5070 Ti",
                "gpu_vram_gb": 15.9,
                "ram_total_gb": 13.8,
                "price_per_hour_inr": 37.0,
                "reliability_score": 5.0,
                "benchmark_tflops": 91.9,
            },
        ]
        gridshare_request.side_effect = [
            {
                "httpStatus": 200,
                "body": inventory,
            },
            {
                "httpStatus": 200,
                "body": inventory,
            },
            {
                "httpStatus": 201,
                "body": {
                    "id": "inst-5070ti",
                    "node_id": "node-5070ti",
                    "rate_per_hr_inr": 37.0,
                },
            },
            {
                "httpStatus": 200,
                "body": {
                    "id": "inst-5070ti",
                    "node_id": "node-5070ti",
                    "rate_per_hr_inr": 37.0,
                },
            },
        ]

        result = app.execute_gridshare_action(
            "gridshare.launch-best-gpu",
            {
                "minVramGb": 11.5,
                "minSystemRamGb": 12,
                "maxHourlyRateInr": 40,
                "minReliabilityScore": 2.5,
                "maxAttempts": 3,
                "diskGb": 50,
                "exposedPorts": [8090],
            },
        )

        self.assertEqual(201, result["httpStatus"])
        selection = result["body"]["bestGpuSelection"]
        self.assertEqual(
            "node-5070ti",
            selection["selectedNodeId"],
        )
        self.assertEqual(
            "RTX 5070 Ti",
            selection["selectedGpu"],
        )
        self.assertEqual(
            1,
            selection["attemptCount"],
        )

        _, _, payload = (
            gridshare_request.call_args_list[2].args
        )
        self.assertEqual(
            (
                "pytorch/pytorch:"
                "2.8.0-cuda12.8-cudnn9-runtime"
            ),
            payload["image"],
        )
        self.assertEqual(
            15.9,
            payload["min_vram_gb"],
        )

    @patch("app.gridshare_request")
    def test_gridshare_launch_best_gpu_falls_back_after_substitution(
        self,
        gridshare_request,
    ):
        inventory = [
            {
                "id": "node-5070ti",
                "is_available": True,
                "cuda_available": True,
                "gpu_name": "RTX 5070 Ti",
                "gpu_vram_gb": 15.9,
                "ram_total_gb": 13.8,
                "price_per_hour_inr": 37.0,
                "reliability_score": 5.0,
                "benchmark_tflops": 91.9,
            },
            {
                "id": "node-5070",
                "is_available": True,
                "cuda_available": True,
                "gpu_name": "RTX 5070",
                "gpu_vram_gb": 11.9,
                "ram_total_gb": 15.5,
                "price_per_hour_inr": 30.0,
                "reliability_score": 2.5,
                "benchmark_tflops": 72.9,
            },
            {
                "id": "node-3060",
                "is_available": True,
                "cuda_available": True,
                "gpu_name": "RTX 3060",
                "gpu_vram_gb": 12.0,
                "ram_total_gb": 13.8,
                "price_per_hour_inr": 15.0,
                "reliability_score": 5.0,
                "benchmark_tflops": 24.6,
            },
        ]
        gridshare_request.side_effect = [
            # Outer atomic inventory lookup.
            {
                "httpStatus": 200,
                "body": inventory,
            },
            # Attempt 1: preferred 5070 Ti.
            {
                "httpStatus": 200,
                "body": inventory,
            },
            {
                "httpStatus": 201,
                "body": {
                    "id": "inst-wrong",
                    "node_id": "node-3060",
                    "rate_per_hr_inr": 15.0,
                },
            },
            {
                "httpStatus": 200,
                "body": {
                    "id": "inst-wrong",
                    "node_id": "node-3060",
                    "rate_per_hr_inr": 15.0,
                },
            },
            {
                "httpStatus": 204,
                "body": {},
            },
            # Attempt 2: preferred 5070.
            {
                "httpStatus": 200,
                "body": inventory,
            },
            {
                "httpStatus": 201,
                "body": {
                    "id": "inst-5070",
                    "node_id": "node-5070",
                    "rate_per_hr_inr": 30.0,
                },
            },
            {
                "httpStatus": 200,
                "body": {
                    "id": "inst-5070",
                    "node_id": "node-5070",
                    "rate_per_hr_inr": 30.0,
                },
            },
        ]

        result = app.execute_gridshare_action(
            "gridshare.launch-best-gpu",
            {
                "minVramGb": 11.5,
                "minSystemRamGb": 12,
                "maxHourlyRateInr": 40,
                "minReliabilityScore": 2.5,
                "maxAttempts": 2,
                "diskGb": 50,
            },
        )

        self.assertEqual(201, result["httpStatus"])
        selection = result["body"]["bestGpuSelection"]
        self.assertEqual(
            "RTX 5070",
            selection["selectedGpu"],
        )
        self.assertEqual(
            2,
            selection["attemptCount"],
        )
        gridshare_request.assert_any_call(
            "DELETE",
            "/v1/instances/inst-wrong",
        )

    @patch("app.gridshare_request")
    def test_gridshare_launch_best_gpu_returns_no_candidate(
        self,
        gridshare_request,
    ):
        gridshare_request.return_value = {
            "httpStatus": 200,
            "body": [
                {
                    "id": "node-small",
                    "is_available": True,
                    "cuda_available": True,
                    "gpu_name": "RTX 4060",
                    "gpu_vram_gb": 8.0,
                    "ram_total_gb": 8.0,
                    "price_per_hour_inr": 12.0,
                    "reliability_score": 5.0,
                    "benchmark_tflops": 25.0,
                }
            ],
        }

        result = app.execute_gridshare_action(
            "gridshare.launch-best-gpu",
            {
                "minVramGb": 12,
                "minSystemRamGb": 12,
                "maxHourlyRateInr": 40,
            },
        )

        self.assertEqual(409, result["httpStatus"])
        self.assertEqual(
            "NO_QUALIFYING_GPU_AVAILABLE",
            result["body"]["status"],
        )
        self.assertEqual(
            1,
            gridshare_request.call_count,
        )

    @patch("app.gridshare_request")
    def test_gridshare_launch_is_constrained(
        self,
        gridshare_request,
    ):
        gridshare_request.side_effect = [
            {
                "httpStatus": 200,
                "body": [
                    {
                        "id": "node-test",
                        "is_available": True,
                        "cuda_available": True,
                        "gpu_name": "RTX 5070 Ti",
                        "gpu_vram_gb": 15.9,
                        "ram_total_gb": 13.8,
                        "price_per_hour_inr": 37.0,
                    }
                ],
            },
            {
                "httpStatus": 201,
                "body": {
                    "id": "inst-test",
                    "node_id": "node-test",
                    "rate_per_hr_inr": 37.0,
                },
            },
            {
                "httpStatus": 200,
                "body": {
                    "id": "inst-test",
                    "node_id": "node-test",
                    "rate_per_hr_inr": 37.0,
                },
            },
        ]

        result = app.execute_gridshare_action(
            "gridshare.instance.launch",
            {
                "nodeId": "node-test",
                "diskGb": 50,
                "image": "gridshare/pytorch:latest",
                "exposedPorts": [8090],
                "maxHourlyRateInr": 37,
            },
        )

        self.assertEqual(201, result["httpStatus"])
        self.assertEqual(3, gridshare_request.call_count)

        launch = gridshare_request.call_args_list[1]
        method, path, payload = launch.args
        self.assertEqual("POST", method)
        self.assertEqual("/v1/instances/", path)
        self.assertEqual(1, payload["gpu_count"])
        self.assertEqual(15.9, payload["min_vram_gb"])
        self.assertEqual(50, payload["disk_gb"])

    @patch("app.gridshare_request")
    def test_gridshare_launch_allows_official_pytorch_image(
        self,
        gridshare_request,
    ):
        gridshare_request.side_effect = [
            {
                "httpStatus": 200,
                "body": [
                    {
                        "id": "node-pytorch",
                        "is_available": True,
                        "cuda_available": True,
                        "gpu_name": "RTX 5070 Ti",
                        "gpu_vram_gb": 15.9,
                        "ram_total_gb": 13.8,
                        "price_per_hour_inr": 37.0,
                    }
                ],
            },
            {
                "httpStatus": 201,
                "body": {
                    "id": "inst-pytorch",
                    "node_id": "node-pytorch",
                    "rate_per_hr_inr": 37.0,
                },
            },
            {
                "httpStatus": 200,
                "body": {
                    "id": "inst-pytorch",
                    "node_id": "node-pytorch",
                    "rate_per_hr_inr": 37.0,
                },
            },
        ]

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
                "maxHourlyRateInr": 37,
            },
        )

        self.assertEqual(201, result["httpStatus"])
        _, _, payload = gridshare_request.call_args_list[1].args
        self.assertEqual(
            (
                "pytorch/pytorch:"
                "2.8.0-cuda12.8-cudnn9-runtime"
            ),
            payload["image"],
        )

    @patch("app.gridshare_request")
    def test_gridshare_launch_uses_explicit_public_key(
        self,
        gridshare_request,
    ):
        gridshare_request.side_effect = [
            {
                "httpStatus": 200,
                "body": [
                    {
                        "id": "node-pytorch",
                        "is_available": True,
                        "cuda_available": True,
                        "gpu_name": "RTX 5070 Ti",
                        "gpu_vram_gb": 15.9,
                        "ram_total_gb": 13.8,
                        "price_per_hour_inr": 37.0,
                    }
                ],
            },
            {
                "httpStatus": 201,
                "body": {
                    "id": "inst-pytorch",
                    "node_id": "node-pytorch",
                    "rate_per_hr_inr": 37.0,
                },
            },
            {
                "httpStatus": 200,
                "body": {
                    "id": "inst-pytorch",
                    "node_id": "node-pytorch",
                    "rate_per_hr_inr": 37.0,
                },
            },
        ]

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
                "maxHourlyRateInr": 37,
                "sshPublicKey": (
                    "ssh-ed25519 "
                    "AAAAC3NzaC1lZDI1NTE5AAAAITest "
                    "content-platform-gridshare"
                ),
            },
        )

        self.assertEqual(201, result["httpStatus"])
        _, _, payload = (
            gridshare_request.call_args_list[1].args
        )
        self.assertEqual(
            (
                "ssh-ed25519 "
                "AAAAC3NzaC1lZDI1NTE5AAAAITest "
                "content-platform-gridshare"
            ),
            payload["ssh_pubkey"],
        )

    @patch("app.gridshare_request")
    def test_gridshare_launch_auto_stops_node_mismatch(
        self,
        gridshare_request,
    ):
        gridshare_request.side_effect = [
            {
                "httpStatus": 200,
                "body": [
                    {
                        "id": "node-requested",
                        "is_available": True,
                        "cuda_available": True,
                        "gpu_name": "RTX 5070 Ti",
                        "gpu_vram_gb": 15.9,
                        "ram_total_gb": 13.8,
                        "price_per_hour_inr": 37.0,
                    },
                    {
                        "id": "node-other",
                        "is_available": True,
                        "cuda_available": True,
                        "gpu_name": "RTX 4060 Laptop GPU",
                        "gpu_vram_gb": 8.0,
                        "ram_total_gb": 7.4,
                        "price_per_hour_inr": 12.0,
                    },
                ],
            },
            {
                "httpStatus": 201,
                "body": {
                    "id": "inst-mismatch",
                    "node_id": "node-other",
                    "rate_per_hr_inr": 12.0,
                },
            },
            {
                "httpStatus": 200,
                "body": {
                    "id": "inst-mismatch",
                    "node_id": "node-other",
                    "rate_per_hr_inr": 12.0,
                },
            },
            {
                "httpStatus": 200,
                "body": {},
            },
        ]

        result = app.execute_gridshare_action(
            "gridshare.instance.launch",
            {
                "nodeId": "node-requested",
                "diskGb": 20,
                "maxHourlyRateInr": 37,
            },
        )

        self.assertEqual(409, result["httpStatus"])
        self.assertEqual(
            "REJECTED_INSTANCE_MISMATCH",
            result["body"]["status"],
        )
        self.assertIn(
            "GPU_MODEL_MISMATCH",
            result["body"]["reasons"],
        )
        gridshare_request.assert_any_call(
            "DELETE",
            "/v1/instances/inst-mismatch",
        )

    @patch("app.gridshare_request")
    def test_gridshare_launch_accepts_equivalent_substitution_meeting_requested_floor(
        self,
        gridshare_request,
    ):
        inventory = [
            {
                "id": "node-preferred",
                "is_available": True,
                "cuda_available": True,
                "hw_class": "cuda",
                "gpu_name": "RTX 3060",
                "gpu_vram_gb": 12.0,
                "ram_total_gb": 15.6,
                "price_per_hour_inr": 15.0,
                "reliability_score": 5.0,
                "benchmark_tflops": 22.1,
            },
            {
                "id": "node-returned",
                "is_available": True,
                "cuda_available": True,
                "hw_class": "cuda",
                "gpu_name": "RTX 3060",
                "gpu_vram_gb": 12.0,
                "ram_total_gb": 13.8,
                "price_per_hour_inr": 15.0,
                "reliability_score": 5.0,
                "benchmark_tflops": 24.6,
            },
        ]
        gridshare_request.side_effect = [
            {"httpStatus": 200, "body": inventory},
            {
                "httpStatus": 201,
                "body": {
                    "id": "inst-equivalent",
                    "node_id": "node-returned",
                    "rate_per_hr_inr": 15.0,
                },
            },
            {
                "httpStatus": 200,
                "body": {
                    "id": "inst-equivalent",
                    "node_id": "node-returned",
                    "rate_per_hr_inr": 15.0,
                },
            },
        ]

        result = app.execute_gridshare_action(
            "gridshare.instance.launch",
            {
                "nodeId": "node-preferred",
                "minVramGb": 12,
                "minSystemRamGb": 12,
                "minReliabilityScore": 2.5,
                "maxHourlyRateInr": 40,
            },
        )

        self.assertEqual(201, result["httpStatus"])
        self.assertEqual(
            "node-returned",
            result["body"]["selection"]["actualNode"]["id"],
        )

    @patch("app.gridshare_request")
    def test_gridshare_launch_rejects_unavailable_requested_node(
        self,
        gridshare_request,
    ):
        gridshare_request.return_value = {
            "httpStatus": 200,
            "body": [
                {
                    "id": "node-requested",
                    "is_available": False,
                    "cuda_available": True,
                }
            ],
        }

        with self.assertRaises(RuntimeError):
            app.execute_gridshare_action(
                "gridshare.instance.launch",
                {
                    "nodeId": "node-requested",
                },
            )

        gridshare_request.assert_called_once_with(
            "GET",
            "/nodes/marketplace",
            query={
                "available_only": "true",
            },
        )

    @patch("app.gridshare_request")
    def test_gridshare_launch_auto_stops_rate_over_ceiling(
        self,
        gridshare_request,
    ):
        gridshare_request.side_effect = [
            {
                "httpStatus": 200,
                "body": [
                    {
                        "id": "node-requested",
                        "is_available": True,
                        "cuda_available": True,
                        "gpu_name": "RTX 5070 Ti",
                        "gpu_vram_gb": 15.9,
                        "ram_total_gb": 13.8,
                        "price_per_hour_inr": 37.0,
                    }
                ],
            },
            {
                "httpStatus": 201,
                "body": {
                    "id": "inst-expensive",
                    "node_id": "node-requested",
                    "rate_per_hr_inr": 45.0,
                },
            },
            {
                "httpStatus": 200,
                "body": {
                    "id": "inst-expensive",
                    "node_id": "node-requested",
                    "rate_per_hr_inr": 45.0,
                },
            },
            {
                "httpStatus": 200,
                "body": {},
            },
        ]

        result = app.execute_gridshare_action(
            "gridshare.instance.launch",
            {
                "nodeId": "node-requested",
                "maxHourlyRateInr": 37,
            },
        )

        self.assertEqual(409, result["httpStatus"])
        self.assertIn(
            "RATE_EXCEEDED",
            result["body"]["reasons"],
        )
        gridshare_request.assert_any_call(
            "DELETE",
            "/v1/instances/inst-expensive",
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
            "/v1/instances/inst_123",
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
            "DELETE",
            "/v1/instances/inst_123",
        )


    def test_episode_transcript_verification_context_maps_to_api(self):
        call = app.command_to_call(
            "episode.transcript-verification-context",
            {"sourceContentId": 95},
        )

        self.assertEqual("GET", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/anime-source-content/95/dub-transcript/verification-context"
            )
        )
        self.assertIsNone(call.body)

    def test_episode_transcript_verification_get_maps_to_api(self):
        call = app.command_to_call(
            "episode.transcript-verification",
            {"sourceContentId": 95},
        )

        self.assertEqual("GET", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/anime-source-content/95/dub-transcript/verification"
            )
        )

    def test_episode_transcript_verification_submit_maps_to_api(self):
        payload = {
            "sourceFingerprint": "source",
            "configFingerprint": "config",
            "rawTranscriptFingerprint": "raw",
            "spans": [],
        }
        call = app.command_to_call(
            "episode.transcript-verification.submit",
            {
                "sourceContentId": 95,
                "payload": payload,
            },
        )

        self.assertEqual("POST", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/anime-source-content/95/dub-transcript/verification"
            )
        )
        self.assertEqual(payload, call.body)

    @patch("app.repo_file_json")
    def test_episode_transcript_verification_submit_supports_repo_file(
        self,
        repo_file_json,
    ):
        payload = {
            "sourceFingerprint": "source",
            "configFingerprint": "config",
            "rawTranscriptFingerprint": "raw",
            "spans": [],
        }
        repo_file_json.return_value = payload

        call = app.command_to_call(
            "episode.transcript-verification.submit",
            {
                "sourceContentId": 95,
                "repoFile": "editorial/s03e09-verification.json",
                "ref": "feature/test",
            },
        )

        repo_file_json.assert_called_once_with(
            "editorial/s03e09-verification.json",
            "feature/test",
        )
        self.assertEqual(payload, call.body)

    def test_analysis_proxy_path_is_constrained_to_proxy_root(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir).resolve()
            proxy = root / "proxy.mp4"
            proxy.write_bytes(b"proxy")
            with patch.object(app, "ANALYSIS_PROXY_ROOT", root):
                resolved = app.validated_analysis_proxy_path("proxy.mp4")
                self.assertEqual(proxy, resolved)
                with self.assertRaises(ValueError):
                    app.validated_analysis_proxy_path("../proxy.mp4")

    def test_mcp_tunnel_status_checks_health_and_readiness(self):
        with patch.object(
            app,
            "endpoint_request",
            side_effect=[
                {"httpStatus": 200, "body": {"rawResponse": "ok"}},
                {"httpStatus": 200, "body": {"rawResponse": "ready"}},
            ],
        ) as endpoint_mock:
            result = app.mcp_tunnel_status()

        self.assertEqual("READY", result["status"])
        self.assertEqual(2, endpoint_mock.call_count)
        self.assertTrue(
            endpoint_mock.call_args_list[0].args[0].url.endswith("/healthz")
        )
        self.assertTrue(
            endpoint_mock.call_args_list[1].args[0].url.endswith("/readyz")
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

    def test_episode_preprocess_batch_maps_to_whitelisted_endpoint(self):
        call = app.command_to_call(
            "episode.preprocess-batch",
            {
                "sourceContentIds": [86, 87, 86],
            },
        )

        self.assertEqual("POST", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/anime-source-content/preprocess-batch"
            )
        )
        self.assertEqual([86, 87], call.body)
        self.assertIn(
            "episode.preprocess-batch",
            app.MUTATING_ACTIONS,
        )

    def test_review_audio_maps_to_bounded_proxy_endpoint(self):
        call = app.command_to_call(
            "review.audio",
            {
                "artifactType": "ANALYSIS_PROXY",
                "artifactId": "anime-analysis-test.mp4",
                "startTimeSeconds": 10.0,
                "endTimeSeconds": 25.0,
            },
        )

        self.assertEqual("POST", call.method)
        self.assertTrue(call.url.endswith("/api/v1/media/review/audio"))
        self.assertEqual(10.0, call.body["startTimeSeconds"])
        self.assertEqual(25.0, call.body["endTimeSeconds"])

        with self.assertRaises(ValueError):
            app.command_to_call(
                "review.audio",
                {
                    "artifactType": "GENERATED_VIDEO",
                    "artifactId": "video.mp4",
                    "startTimeSeconds": 0.0,
                    "endTimeSeconds": 5.0,
                },
            )

        long_call = app.command_to_call(
            "review.audio",
            {
                "artifactType": "ANALYSIS_PROXY",
                "artifactId": "anime-analysis-test.mp4",
                "startTimeSeconds": 0.0,
                "endTimeSeconds": 120.0,
            },
        )
        self.assertEqual(120.0, long_call.body["endTimeSeconds"])

    def test_review_audio_transcript_full_maps_to_proxy_endpoint(self):
        call = app.command_to_call(
            "review.audio-transcript-full",
            {
                "artifactType": "ANALYSIS_PROXY",
                "artifactId": "anime-analysis-test.mp4",
                "language": "en",
                "verificationModel": "large-v3",
            },
        )

        self.assertEqual("POST", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/media/review/audio-transcript-full"
            )
        )
        self.assertEqual(
            "anime-analysis-test.mp4",
            call.body["artifactId"],
        )
        self.assertEqual("large-v3", call.body["verificationModel"])

    def test_source_segments_maps_to_read_only_source_endpoint(self):
        call = app.command_to_call(
            "source.segments",
            {"sourceContentId": 94},
        )

        self.assertEqual("GET", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/source-content/94/segments"
            )
        )
        self.assertNotIn(
            "source.segments",
            app.MUTATING_ACTIONS,
        )

    def test_external_editorial_persistence_actions_map_to_whitelisted_endpoints(self):
        package_payload = {
            "sourceFingerprint": "source-fingerprint",
            "contextFingerprint": "context-fingerprint",
            "candidates": [{"candidateKey": "candidate-1"}],
        }
        package_get = app.command_to_call(
            "moment.editorial-package.get",
            {"sourceContentId": 94},
        )
        package_submit = app.command_to_call(
            "moment.editorial-package.submit",
            {
                "sourceContentId": 94,
                "payload": package_payload,
            },
        )

        self.assertEqual("GET", package_get.method)
        self.assertTrue(
            package_get.url.endswith(
                "/api/v1/anime-source-content/94/moment-hook-candidates"
            )
        )
        self.assertEqual("POST", package_submit.method)
        self.assertEqual(package_payload, package_submit.body)
        self.assertIn(
            "moment.editorial-package.submit",
            app.MUTATING_ACTIONS,
        )

        script_payload = {
            "candidateKey": "candidate-1",
            "title": "title",
        }
        script_get = app.command_to_call(
            "moment.editorial-script.get",
            {
                "sourceContentId": 94,
                "candidateKey": "candidate-1",
            },
        )
        script_submit = app.command_to_call(
            "moment.editorial-script.submit",
            {
                "sourceContentId": 94,
                "payload": script_payload,
            },
        )

        self.assertEqual("GET", script_get.method)
        self.assertTrue(
            script_get.url.endswith(
                "/api/v1/anime-source-content/94/moment-hook-scripts/candidate-1"
            )
        )
        self.assertEqual("POST", script_submit.method)
        self.assertEqual(script_payload, script_submit.body)
        self.assertIn(
            "moment.editorial-script.submit",
            app.MUTATING_ACTIONS,
        )

        preview = app.command_to_call(
            "moment.final-plan.preview",
            {
                "sourceContentId": 94,
                "candidateKey": "candidate-1",
            },
        )
        self.assertEqual("GET", preview.method)
        self.assertTrue(
            preview.url.endswith(
                "/api/v1/anime-source-content/94/moment-hook/final-editorial-plan-preview/candidate-1"
            )
        )

    def test_moment_retry_uses_only_existing_scoped_job_endpoint(self):
        call = app.command_to_call(
            "moment.retry",
            {"sourceContentId": 95, "mediaJobId": 37},
        )
        self.assertEqual("POST", call.method)
        self.assertTrue(call.url.endswith(
            "/api/v1/anime-source-content/95/moment-hook/jobs/37/retry"
        ))
        self.assertIn("moment.retry", app.MUTATING_ACTIONS)
        with self.assertRaises(ValueError):
            app.command_to_call(
                "moment.retry",
                {"sourceContentId": 95, "mediaJobId": 0},
            )

    def test_recap_series_control_bridge_is_draft_only_and_requires_fresh_youtube(self):
        body = {
            "sourceFingerprint": "fixed-source-fingerprint",
            "seriesRevision": "sendai-recap-r1",
            "requiredBeatIds": ["B1", "B2"],
            "parts": [
                {"partNumber": 1},
                {"partNumber": 2},
            ],
        }
        register = app.command_to_call(
            "recap.series.register",
            {"sourceContentId": 119, "payload": body},
        )
        self.assertEqual("POST", register.method)
        self.assertEqual(body, register.body)
        self.assertTrue(register.url.endswith(
            "/api/v1/anime-source-content/119/recap-series"
        ))
        self.assertIn("recap.series.register", app.MUTATING_ACTIONS)
        self.assertIn("recap.series.register", app.NEXT_SHORT_START_GUARDED_ACTIONS)
        current = app.command_to_call(
            "recap.series.get",
            {"sourceContentId": 119, "seriesRevision": "sendai-recap-r1"},
        )
        self.assertEqual("GET", current.method)
        self.assertTrue(current.url.endswith(
            "/api/v1/anime-source-content/119/recap-series/sendai-recap-r1"
        ))
        for revision in ("../../admin", "", "bad?name"):
            with self.assertRaises(ValueError):
                app.command_to_call(
                    "recap.series.get",
                    {"sourceContentId": 119, "seriesRevision": revision},
                )
        with self.assertRaises(ValueError):
            app.command_to_call(
                "recap.series.register",
                {"sourceContentId": 119, "payload": {"parts": [{"partNumber": 1}]}},
            )
        with self.assertRaises(ValueError):
            app.command_to_call(
                "recap.series.register",
                {"sourceContentId": 119, "repoFile": "../untrusted.json"},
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

    def test_visual_finish_benchmark_maps_to_media_worker(self):
        payload = {
            "inputName": "content-94.mp4",
            "ranges": [
                {
                    "label": "hook",
                    "startTimeSeconds": 1.0,
                    "endTimeSeconds": 3.0,
                }
            ],
            "candidates": ["lanczos", "cas018"],
        }

        call = app.command_to_call(
            "media.visual-finish-benchmark",
            {"payload": payload},
        )

        self.assertEqual("POST", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/media/visual-finish-benchmark"
            )
        )
        self.assertEqual(payload, call.body)
        self.assertIn(
            "media.visual-finish-benchmark",
            app.MUTATING_ACTIONS,
        )

    def test_visual_finish_master_maps_to_media_worker(self):
        payload = {
            "inputName": "source94.mp4",
            "outputName": "source94-4k-cas018.mp4",
            "profile": "cas018",
            "expectedInputSha256": "a" * 64,
        }

        call = app.command_to_call(
            "media.visual-finish-master",
            {"payload": payload},
        )

        self.assertEqual("POST", call.method)
        self.assertTrue(
            call.url.endswith(
                "/api/v1/media/visual-finish-master"
            )
        )
        self.assertEqual(payload, call.body)
        self.assertIn(
            "media.visual-finish-master",
            app.MUTATING_ACTIONS,
        )

    @patch("app.endpoint_request")
    @patch.object(app, "repo_file_json")
    def test_generic_episode_recap_archive_is_guarded_source_manifest_not_analytics(
        self, repo_file, request,
    ):
        manifest = {
            "animeTitle": "JJK", "season": 2, "episode": 1,
            "sourceContentId": 86,
            "seriesRevision": "jjk-s02e01-hidden-inventory-recap-r1",
            "files": [
                {"partNumber": n,
                 "fileName": f"source86-jjk-s02e01-recap-part{n}-accepted.mp4",
                 "expectedSha256": "a"*64}
                for n in range(1, 5)
            ],
        }
        repo_file.return_value = manifest
        action = "media.episode-recap-archive"
        self.assertIn(action, app.MUTATING_ACTIONS)
        self.assertNotIn(action, app.NEXT_SHORT_START_GUARDED_ACTIONS)
        call = app.command_to_call(
            action,
            {"repoFile": "docs/short-production-runs/verified-s02e01-recap-manifest.json"},
        )
        self.assertEqual(call.method, "POST")
        self.assertTrue(call.url.endswith("/api/v1/media/episode-recap/archive"))
        self.assertEqual(call.body, manifest)
        for path in ("../../secret.json", "docs/short-production-runs/evil.py",
                     "https://example.com/manifest.json"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                app.command_to_call(action, {"repoFile": path})


    @patch.object(app, "repo_file_json")
    def test_episode_highlight_archive_source_only_and_no_extra_final_copy(self, repo_file):
        payload = {
            "animeTitle": "JJK", "season": 2, "episode": 3,
            "sourceContentId": 88,
            "collectionRevision": "source88-jjk-s02e03-highlights-r1",
            "files": [
                {"highlightNumber": n,
                 "fileName": f"source88-jjk-s02e03-highlight-{n:02d}-real-amv.mp4",
                 "expectedSha256": "a" * 64}
                for n in range(1, 5)
            ],
        }
        repo_file.return_value = payload
        action = "media.episode-highlight-archive"
        self.assertIn(action, app.MUTATING_ACTIONS)
        self.assertNotIn(action, app.NEXT_SHORT_START_GUARDED_ACTIONS)
        call = app.command_to_call(
            action,
            {"repoFile": "docs/short-production-runs/source88-highlights-qa-archive-v1.json"},
        )
        self.assertEqual("POST", call.method)
        self.assertTrue(call.url.endswith("/api/v1/media/episode-highlight/archive"))
        self.assertEqual(payload, call.body)
        for invalid_path in ("../../secrets.json", "docs/short-production-runs/evil.py",
                             "https://example.com/manifest.json"):
            with self.subTest(path=invalid_path), self.assertRaises(ValueError):
                app.command_to_call(action, {"repoFile": invalid_path})
        with self.assertRaises(ValueError):
            app.command_to_call(action, {"repoFile": "docs/short-production-runs/source88-highlights-qa-archive-v1.json", "destination": "generated/final"})
        repo_file.return_value = dict(payload, destination="generated/final")
        with self.assertRaises(ValueError):
            app.command_to_call(action, {
                "repoFile": "docs/short-production-runs/source88-highlights-qa-archive-v1.json"
            })

    @patch.object(app, "repo_file_json")
    def test_episode_four_exact_four_reconcile_is_restricted_and_no_final(self, repo_file):
        payload = {
            "animeTitle": "JJK", "season": 2, "episode": 4,
            "sourceContentId": 89,
            "collectionRevision": "e04-four-selected-only-r1",
            "reconcileExactSelection": True,
            "files": [
                {"highlightNumber": n,
                 "fileName": f"source89-jjk-s02e04-highlight-{n:02d}-approved.mp4",
                 "expectedSha256": "a" * 64}
                for n in range(1, 5)
            ],
        }
        repo_file.return_value = payload
        args = {"repoFile": "docs/short-production-runs/e04-all-four-owner-selection.json",
                "ref": "feature/engagement-bait-cross-episode-render"}
        call = app.command_to_call("media.episode-highlight-archive", args)
        self.assertEqual(call.method, "POST")
        self.assertTrue(call.url.endswith("/api/v1/media/episode-highlight/archive"))
        self.assertEqual(call.body, payload)
        for wrong in (
                dict(payload, files=payload["files"][2:]),
                dict(payload, sourceContentId=90),
                dict(payload, episode=5),
                dict(payload, reconcileExactSelection=False)):
            with self.subTest(wrong=wrong):
                repo_file.return_value = wrong
                with self.assertRaises(ValueError):
                    app.command_to_call("media.episode-highlight-archive", args)
        self.assertNotIn("media.episode-highlight-archive",
                         app.NEXT_SHORT_START_GUARDED_ACTIONS)

    @patch("app.endpoint_request")
    def test_sendai_recap_archive_is_no_arg_local_write_without_analytics(
        self, request,
    ):
        self.assertNotIn(
            "media.sendai-recap-series-archive",
            app.NEXT_SHORT_START_GUARDED_ACTIONS,
        )
        self.assertIn("media.sendai-recap-series-archive", app.MUTATING_ACTIONS)
        request.return_value = {
            "httpStatus": 200,
            "body": {"status": "ARCHIVED_SIX_VERIFIED_MP4S"},
        }
        result = app.execute_action("media.sendai-recap-series-archive", {})
        self.assertEqual("ARCHIVED_SIX_VERIFIED_MP4S",
                         result["body"]["status"])
        self.assertEqual(1, request.call_count)
        call = request.call_args.args[0]
        self.assertEqual("POST", call.method)
        self.assertTrue(
            call.url.endswith("/api/v1/media/sendai-recap-series-archive")
        )
        self.assertEqual({}, call.body)
        with self.assertRaises(ValueError):
            app.command_to_call(
                "media.sendai-recap-series-archive",
                {"destination": "../untrusted-folder"},
            )

    def test_sendai_recap_white_brand_finish_maps_only_exact_parts(self):
        for part in (1, 2, 3):
            call = app.command_to_call(
                "media.sendai-recap-white-brand-finish",
                {"partNumber": part},
            )
            self.assertEqual("POST", call.method)
            self.assertTrue(
                call.url.endswith("/api/v1/media/sendai-recap-white-brand-finish")
            )
            self.assertEqual({"partNumber": part}, call.body)
        self.assertIn(
            "media.sendai-recap-white-brand-finish",
            app.MUTATING_ACTIONS,
        )
        for bad in (0, 4, "foo", None):
            with self.subTest(bad=bad):
                with self.assertRaises((ValueError, TypeError)):
                    app.command_to_call(
                        "media.sendai-recap-white-brand-finish",
                        {"partNumber": bad},
                    )

    def test_sendai_recap_retention_finish_is_exact_part_allowlisted(self):
        for part in (1, 2, 3):
            call = app.command_to_call(
                "media.sendai-recap-retention-fix",
                {"partNumber": part},
            )
            self.assertEqual("POST", call.method)
            self.assertTrue(
                call.url.endswith("/api/v1/media/sendai-recap-retention-fix")
            )
            self.assertEqual({"partNumber": part}, call.body)
        self.assertIn(
            "media.sendai-recap-retention-fix",
            app.MUTATING_ACTIONS,
        )
        for bad in (-1, 0, 4, "foo", None):
            with self.subTest(bad=bad):
                with self.assertRaises((ValueError, TypeError)):
                    app.command_to_call(
                        "media.sendai-recap-retention-fix",
                        {"partNumber": bad},
                    )

    def test_visual_finish_master_requires_payload_object(self):
        with self.assertRaises(ValueError):
            app.command_to_call(
                "media.visual-finish-master",
                {"payload": []},
            )

    def test_visual_finish_benchmark_requires_payload_object(self):
        with self.assertRaises(ValueError):
            app.command_to_call(
                "media.visual-finish-benchmark",
                {"payload": []},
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


    def test_local_media_subtitle_transcript_is_bounded_to_selected_stream(self):
        call = app.command_to_call(
            "local-media.subtitle-transcript",
            {"relativePath": "episode.mkv", "subtitleStreamIndex": 3},
        )
        self.assertEqual("POST", call.method)
        self.assertEqual(
            app.MEDIA_WORKER_BASE_URL + "/api/v1/media/local-episode/transcript",
            call.url,
        )
        self.assertEqual(
            {"relativePath": "episode.mkv", "subtitleStreamIndex": 3},
            call.body,
        )
        for invalid in (-1, "3", 1.5, None, True):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                app.command_to_call(
                    "local-media.subtitle-transcript",
                    {"relativePath": "episode.mkv",
                     "subtitleStreamIndex": invalid},
                )


    def test_source_cc_forced_alignment_requires_bounded_explicit_stream(self):
        args = {
            "relativePath": "JJK/S03E09.mkv",
            "startTimeSeconds": 345.0,
            "endTimeSeconds": 375.0,
            "subtitleStreamIndex": 3,
            "audioStreamIndex": 1,
            "language": "en",
        }
        call = app.command_to_call("local-media.dub-cc-forced-align-window", args)
        self.assertEqual("POST", call.method)
        self.assertTrue(call.url.endswith(
            "/api/v1/media/local-episode/dub-transcript/cc-forced-align-window"
        ))
        self.assertEqual(args, call.body)
        for change in (
            {"endTimeSeconds": 376.0},
            {"startTimeSeconds": -1},
            {"endTimeSeconds": 345},
            {"subtitleStreamIndex": None},
            {"subtitleStreamIndex": "3"},
            {"subtitleStreamIndex": 2.2},
            {"audioStreamIndex": -1},
            {"language": "ja"},
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                app.command_to_call(
                    "local-media.dub-cc-forced-align-window",
                    {**args, **change},
                )

    def test_bounded_cc_cue_end_slack_requires_explicit_opt_in(self):
        args = {
            "relativePath": "JJK/S03E09.mkv",
            "startTimeSeconds": 345.9,
            "endTimeSeconds": 349.4,
            "subtitleStreamIndex": 3,
            "audioStreamIndex": 1,
            "language": "en",
        }
        default = app.command_to_call("local-media.dub-cc-forced-align-window", args)
        self.assertNotIn("cueEndSlackSeconds", default.body)
        relaxed = app.command_to_call(
            "local-media.dub-cc-forced-align-window",
            {**args, "cueEndSlackSeconds": 0.9},
        )
        self.assertEqual(0.9, relaxed.body["cueEndSlackSeconds"])
        for invalid in (-0.01, 1.26, float("nan"), True, "0.9"):
            with self.subTest(slack=invalid), self.assertRaises(ValueError):
                app.command_to_call(
                    "local-media.dub-cc-forced-align-window",
                    {**args, "cueEndSlackSeconds": invalid},
                )



class FinalShortPromotionControlTests(unittest.TestCase):
    def test_qa_gated_manual_final_promotion_maps_to_local_worker(self):
        args = {
            "sourceContentId": 94, "candidateIndex": 1, "mediaJobId": 36,
            "sourceFileName": "content-94-moment-hook-candidate-1-naoya-eg-r90e980ca.mp4",
            "expectedSha256": "7a68fecb7f57143757ad2f8c2e5f3e1b0a8324be17e12b2485c8200818720353",
            "qaStatus": "PASS", "overallScore": 8.5,
            "hookScore": 8.3, "pacingScore": 8.2,
            "criticalDefects": False,
            "qaEvidencePath": "docs/GENERATED_SHORT_SCORES.md",
        }
        call = app.command_to_call("media.final-short.promote", args)
        self.assertEqual("POST", call.method)
        self.assertTrue(call.url.endswith("/api/v1/media/final-short/promote"))
        self.assertEqual(args, call.body)
        self.assertIn("media.final-short.promote", app.MUTATING_ACTIONS)
        self.assertNotIn("youtube", call.url)

        for bad in (
            {"qaStatus": "HOLD"}, {"criticalDefects": True},
            {"candidateIndex": -1}, {"candidateIndex": "1"},
        ):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                app.command_to_call("media.final-short.promote", {**args, **bad})


class Source119V57PromotionControlTests(unittest.TestCase):
    def test_v57_repo_direct_render_promotion_requires_explicit_safe_qa(self):
        args = {
            "sourceContentId": 119,
            "candidateIndex": 0,
            "renderControlIssueNumber": 4238,
            "renderRepoFile": (
                "docs/short-production-runs/"
                "2026-10-15-source119-ryu-v57-actor-first-publish-candidate.json"
            ),
            "sourceFileName": (
                "source119-ryu-actor-first-vibrant-cinema-publish-review-v5-7.mp4"
            ),
            "expectedSha256": "a" * 64,
            "qaEvidencePath": (
                "docs/short-production-runs/"
                "2026-10-15-source119-ryu-v57-publish-qa-run.md"
            ),
            "qaStatus": "PASS",
            "overallScore": 8.5,
            "hookScore": 8.7,
            "pacingScore": 8.3,
            "criticalDefects": False,
        }
        call = app.command_to_call(
            "media.final-short.promote-source119-v57", args
        )
        self.assertEqual("POST", call.method)
        self.assertTrue(call.url.endswith(
            "/api/v1/media/final-short/promote-source119-v57"
        ))
        self.assertEqual(args, call.body)
        for bad in (
            {"qaStatus": "HOLD"},
            {"criticalDefects": True},
        ):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                app.command_to_call(
                    "media.final-short.promote-source119-v57",
                    {**args, **bad},
                )
        with self.assertRaises(ValueError):
            missing = dict(args)
            del missing["renderControlIssueNumber"]
            app.command_to_call(
                "media.final-short.promote-source119-v57",
                missing,
            )


class Source119UroV1PromotionControlTests(unittest.TestCase):
    def test_uro_v1_repo_direct_render_promotion_requires_explicit_safe_qa(self):
        args = {
            "sourceContentId": 119,
            "candidateIndex": 2,
            "renderControlIssueNumber": 4288,
            "renderRepoFile": (
                "docs/short-production-runs/"
                "2026-10-16-source119-uro-sky-grudge-production-v1.json"
            ),
            "sourceFileName": (
                "source119-uro-sky-and-grudge-production-v1.mp4"
            ),
            "expectedSha256": "a" * 64,
            "qaEvidencePath": (
                "docs/short-production-runs/"
                "2026-10-16-source119-uro-final-p06-qa-v1.md"
            ),
            "qaStatus": "PASS",
            "overallScore": 8.5,
            "hookScore": 8.7,
            "pacingScore": 8.3,
            "criticalDefects": False,
        }
        call = app.command_to_call(
            "media.final-short.promote-source119-uro-v1", args
        )
        self.assertEqual("POST", call.method)
        self.assertTrue(call.url.endswith(
            "/api/v1/media/final-short/promote-source119-uro-v1"
        ))
        self.assertEqual(args, call.body)
        for bad in (
            {"qaStatus": "HOLD"},
            {"criticalDefects": True},
        ):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                app.command_to_call(
                    "media.final-short.promote-source119-uro-v1",
                    {**args, **bad},
                )
        with self.assertRaises(ValueError):
            missing = dict(args)
            del missing["renderControlIssueNumber"]
            app.command_to_call(
                "media.final-short.promote-source119-uro-v1",
                missing,
            )


class Source119UroV3PromotionControlTests(unittest.TestCase):
    def test_uro_v3_repo_direct_render_promotion_requires_explicit_safe_qa(self):
        args = {
            "sourceContentId": 119,
            "candidateIndex": 2,
            "renderControlIssueNumber": 4316,
            "renderRepoFile": (
                "docs/short-production-runs/"
                "2026-10-16-source119-uro-ancient-grudge-production-v3.json"
            ),
            "sourceFileName": (
                "source119-uro-ancient-grudge-cinematic-production-v3.mp4"
            ),
            "expectedSha256": "a" * 64,
            "qaEvidencePath": (
                "docs/short-production-runs/"
                "2026-10-16-source119-uro-v3-actual-production-qa.md"
            ),
            "qaStatus": "PASS",
            "overallScore": 8.5,
            "hookScore": 8.7,
            "pacingScore": 8.3,
            "criticalDefects": False,
        }
        call = app.command_to_call(
            "media.final-short.promote-source119-uro-v3", args
        )
        self.assertEqual("POST", call.method)
        self.assertTrue(call.url.endswith(
            "/api/v1/media/final-short/promote-source119-uro-v3"
        ))
        self.assertEqual(args, call.body)
        for bad in (
            {"qaStatus": "HOLD"},
            {"criticalDefects": True},
        ):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                app.command_to_call(
                    "media.final-short.promote-source119-uro-v3",
                    {**args, **bad},
                )
        with self.assertRaises(ValueError):
            missing = dict(args)
            del missing["renderControlIssueNumber"]
            app.command_to_call(
                "media.final-short.promote-source119-uro-v3",
                missing,
            )


class Source119UroV4PromotionControlTests(unittest.TestCase):
    def test_uro_v4_repo_direct_render_promotion_requires_explicit_safe_qa(self):
        args = {
            "sourceContentId": 119,
            "candidateIndex": 2,
            "renderControlIssueNumber": 4340,
            "renderRepoFile": (
                "docs/short-production-runs/"
                "2026-10-16-source119-uro-ancient-grudge-production-v3.json"
            ),
            "sourceFileName": (
                "source119-uro-ancient-grudge-cinematic-production-v3.mp4"
            ),
            "expectedSha256": "a" * 64,
            "qaEvidencePath": (
                "docs/short-production-runs/"
                "2026-10-16-source119-uro-v4-one-revision-preflight-and-final-qa.md"
            ),
            "qaStatus": "PASS",
            "overallScore": 8.5,
            "hookScore": 8.7,
            "pacingScore": 8.3,
            "criticalDefects": False,
        }
        call = app.command_to_call(
            "media.final-short.promote-source119-uro-v4", args
        )
        self.assertEqual("POST", call.method)
        self.assertTrue(call.url.endswith(
            "/api/v1/media/final-short/promote-source119-uro-v4"
        ))
        self.assertEqual(args, call.body)
        for bad in (
            {"qaStatus": "HOLD"},
            {"criticalDefects": True},
        ):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                app.command_to_call(
                    "media.final-short.promote-source119-uro-v4",
                    {**args, **bad},
                )
        with self.assertRaises(ValueError):
            missing = dict(args)
            del missing["renderControlIssueNumber"]
            app.command_to_call(
                "media.final-short.promote-source119-uro-v4",
                missing,
            )




class YouTubeLivePreflightControlTests(unittest.TestCase):
    def test_read_only_preflight_action_calls_direct_google_backed_endpoint(self):
        for trigger in ("NEXT_SHORT_START", "SCHEDULE_RECOMMENDATION"):
            with self.subTest(trigger=trigger):
                call = app.command_to_call(
                    "youtube.analytics.live-preflight",
                    {"trigger": trigger, "days": 28},
                )
                self.assertEqual("GET", call.method)
                self.assertTrue(call.url.endswith(
                    "/api/v1/youtube/analytics/live-preflight"
                    f"?trigger={trigger}&days=28"
                ))
                self.assertIsNone(call.body)
        self.assertNotIn(
            "youtube.analytics.live-preflight", app.MUTATING_ACTIONS
        )

    @patch("app.endpoint_request")
    def test_short_creative_action_auto_checks_google_before_start(self, request):
        request.side_effect = [
            {"httpStatus": 200, "body": {
                "trigger": "NEXT_SHORT_START",
                "apiDirectResponseVerified": True,
                "status": "LIVE_YOUTUBE_API_PREFLIGHT_PASSED_WITH_STUDIO_CHECKS_PENDING",
                "requestedAt": "2026-10-17T11:00:00Z",
                "completedAt": "2026-10-17T11:00:01Z",
                "channelId": "mine",
            }},
            {"httpStatus": 200, "body": {"status": "QUEUED"}},
        ]
        result = app.execute_action("episode.creative", {"sourceContentId": 119})
        self.assertEqual(2, request.call_count)
        first_url = request.call_args_list[0].args[0].url
        last_url = request.call_args_list[1].args[0].url
        self.assertIn("/api/v1/youtube/analytics/live-preflight", first_url)
        self.assertIn("trigger=NEXT_SHORT_START", first_url)
        self.assertIn("/api/v1/anime-source-content/119/creative", last_url)
        self.assertTrue(result["liveYouTubePreflight"]["apiDirectResponseVerified"])

    @patch("app.repo_file_json")
    @patch("app.endpoint_request")
    def test_locked_render_does_not_call_analytics_even_if_google_is_down(
        self, request, repo_json,
    ):
        # P01 plan already exists. P06 is deterministic execution, not a new
        # discovery/scheduling decision. Google HTTP503 must not stop FFmpeg.
        self.assertNotIn(
            "media.render-repo-file", app.NEXT_SHORT_START_GUARDED_ACTIONS
        )
        for action in (
            "media.render", "moment.queue", "moment.queue-all",
            "moment.retry",
        ):
            self.assertNotIn(action, app.NEXT_SHORT_START_GUARDED_ACTIONS)
        self.assertIn("moment.plan", app.NEXT_SHORT_START_GUARDED_ACTIONS)
        self.assertIn("episode.creative", app.NEXT_SHORT_START_GUARDED_ACTIONS)
        self.assertIn("recap.series.register", app.NEXT_SHORT_START_GUARDED_ACTIONS)
        repo_json.return_value = {
            "outputName": "source119-recap-render.mp4",
            "scenes": [{"order": 0, "type": "NARRATION_OVER_SOURCE"}],
        }
        request.return_value = {
            "httpStatus": 200,
            "body": {"filePath": "generated/videos/source119-recap-render.mp4"},
        }
        result = app.execute_action(
            "media.render-repo-file",
            {"repoFile": "docs/short-production-runs/approved-scene.json",
             "ref": "feature/engagement-bait-cross-episode-render"},
        )
        self.assertEqual(1, request.call_count)
        call = request.call_args.args[0]
        self.assertTrue(call.url.endswith("/api/v1/media/render-creative"))
        self.assertNotIn("liveYouTubePreflight", result)

    @patch("app.endpoint_request")
    def test_short_generation_fail_closed_if_api_result_not_verified(self, request):
        request.return_value = {
            "httpStatus": 200, "body": {
                "status": "STALE_DB_ONLY", "apiDirectResponseVerified": False,
            }
        }
        with self.assertRaisesRegex(RuntimeError, "LIVE_YOUTUBE_API_PREFLIGHT_BLOCKED"):
            app.execute_action("episode.creative", {"sourceContentId": 119})
        self.assertEqual(1, request.call_count)

    def test_preflight_rejects_unknown_trigger_or_days(self):
        for args in (
            {}, {"trigger": "NEXT_SHORT_START", "days": 1},
            {"trigger": "NEXT_SHORT_START", "days": 91},
            {"trigger": "CACHED_DB_ONLY"},
        ):
            with self.subTest(args=args), self.assertRaises(ValueError):
                app.command_to_call("youtube.analytics.live-preflight", args)


    @patch("app.endpoint_request")
    def test_stickman_v0_local_render_is_bounded_and_has_no_youtube_dependency(
        self, endpoint,
    ):
        self.assertIn("media.stickman-v0.render", app.MUTATING_ACTIONS)
        self.assertNotIn(
            "media.stickman-v0.render",
            app.NEXT_SHORT_START_GUARDED_ACTIONS,
        )
        endpoint.return_value = {
            "httpStatus": 200,
            "body": {
                "filePath": "generated/videos/stickman-two-minute-rule-vertical-worker-v1.mp4",
                "status": "RENDERED",
            },
        }
        actual = app.execute_action("media.stickman-v0.render", {})
        self.assertEqual("RENDERED", actual["body"]["status"])
        self.assertEqual(1, endpoint.call_count)
        call = endpoint.call_args.args[0]
        self.assertEqual("POST", call.method)
        self.assertTrue(call.url.endswith("/api/v1/media/stickman-v0/render"))
        self.assertEqual({}, call.body)
        for bad in (
            {"path": "../other.mp4"},
            {"outputName": "override.mp4"},
            {"script": "arbitrary"},
            {"youtubeUpload": True},
        ):
            with self.assertRaises(ValueError):
                app.command_to_call("media.stickman-v0.render", bad)


    @patch("app.endpoint_request")
    def test_zombie_kokoro_render_is_fixed_local_9_by_16_action(self, endpoint):
        self.assertIn("media.stickman-zombie-v1.render",app.MUTATING_ACTIONS)
        self.assertNotIn(
            "media.stickman-zombie-v1.render",
            app.NEXT_SHORT_START_GUARDED_ACTIONS,
        )
        endpoint.return_value = {
            "httpStatus":200,
            "body":{
                "status":"RENDERED",
                "filePath":"generated/videos/stickman-zombie-survival-kokoro-cinematic-v1.mp4",
                "ttsEngine":"kokoro",
            },
        }
        result=app.execute_action("media.stickman-zombie-v1.render",{})
        self.assertEqual("kokoro",result["body"]["ttsEngine"])
        self.assertEqual(1,endpoint.call_count)
        call=endpoint.call_args.args[0]
        self.assertEqual("POST",call.method)
        self.assertTrue(call.url.endswith("/api/v1/media/stickman-zombie-v1/render"))
        self.assertEqual({},call.body)
        for bad in (
            {"path":"/etc/passwd"},
            {"script":"arbitrary"},
            {"url":"https://example.org/"},
            {"upload":True},
            {"outputName":"override.mp4"},
        ):
            with self.assertRaises(ValueError):
                app.command_to_call("media.stickman-zombie-v1.render",bad)


    @patch("app.endpoint_request")
    def test_zombie_v2_master_is_fixed_local_no_youtube_action(self, endpoint):
        self.assertIn("media.stickman-zombie-v2.master-audio",app.MUTATING_ACTIONS)
        self.assertNotIn("media.stickman-zombie-v2.master-audio",
                         app.NEXT_SHORT_START_GUARDED_ACTIONS)
        endpoint.return_value={
            "httpStatus":200,
            "body":{"status":"MASTERED",
                    "filePath":"generated/videos/stickman-zombie-survival-kokoro-cinematic-mastered-v2.mp4"}
        }
        result=app.execute_action("media.stickman-zombie-v2.master-audio",{})
        self.assertEqual("MASTERED",result["body"]["status"])
        self.assertEqual(1,endpoint.call_count)
        call=endpoint.call_args.args[0]
        self.assertEqual("POST",call.method)
        self.assertTrue(call.url.endswith("/api/v1/media/stickman-zombie-v2/master-audio"))
        self.assertEqual({},call.body)
        for args in ({"path":"../../"}, {"upload":True},{"targetLufs":-3},
                     {"source":"another.mp4"}):
            with self.assertRaises(ValueError):
                app.command_to_call("media.stickman-zombie-v2.master-audio",args)


    @patch("app.endpoint_request")
    def test_whiteboard_stickman_comic_v3_only_fixed_safe_local_render(self, endpoint):
        self.assertIn("media.stickman-comic-v3.render",app.MUTATING_ACTIONS)
        self.assertNotIn(
            "media.stickman-comic-v3.render",
            app.NEXT_SHORT_START_GUARDED_ACTIONS,
        )
        endpoint.return_value={"httpStatus":200,"body":{
            "status":"RENDERED",
            "filePath":"generated/videos/stickman-zombie-whiteboard-comic-action-v3.mp4",
            "visualStyle":"WHITEBOARD_BLACK_INK",
            "ttsEngine":"kokoro",
        }}
        result=app.execute_action("media.stickman-comic-v3.render",{})
        self.assertEqual("WHITEBOARD_BLACK_INK",result["body"]["visualStyle"])
        self.assertEqual(1,endpoint.call_count)
        call=endpoint.call_args.args[0]
        self.assertEqual("POST",call.method)
        self.assertTrue(call.url.endswith("/api/v1/media/stickman-comic-v3/render"))
        self.assertEqual({},call.body)
        for invalid in (
            {"script":"override"},
            {"command":"rm -rf /"},
            {"path":"../../other.mp4"},
            {"imageUrl":"https://example.com"},
            {"uploadToYouTube":True},
        ):
            with self.assertRaises(ValueError):
                app.command_to_call("media.stickman-comic-v3.render",invalid)


    @patch("app.endpoint_request")
    def test_expressive_whiteboard_v4_fixed_local_only(self, endpoint):
        self.assertIn("media.stickman-comic-v4.render",app.MUTATING_ACTIONS)
        self.assertNotIn(
            "media.stickman-comic-v4.render",
            app.NEXT_SHORT_START_GUARDED_ACTIONS,
        )
        endpoint.return_value={"httpStatus":200,"body":{
            "status":"RENDERED",
            "filePath":"generated/videos/stickman-zombie-whiteboard-expressive-comic-v4.mp4",
            "visualStyle":"WHITEBOARD_HAND_DRAWN_COMIC",
            "ttsEngine":"kokoro",
        }}
        out=app.execute_action("media.stickman-comic-v4.render",{})
        self.assertEqual("WHITEBOARD_HAND_DRAWN_COMIC",out["body"]["visualStyle"])
        call=endpoint.call_args.args[0]
        self.assertEqual("POST",call.method)
        self.assertTrue(call.url.endswith("/api/v1/media/stickman-comic-v4/render"))
        self.assertEqual({},call.body)
        for invalid in ({"script":"override"},{"path":"../"},{"url":"https://example.com"},
                        {"videoName":"test.mp4"},{"youtubeUpload":True}):
            with self.assertRaises(ValueError):
                app.command_to_call("media.stickman-comic-v4.render",invalid)

    @patch("app.endpoint_request")
    def test_stickman_svg_run_reference_is_no_arg_local_only(self, endpoint):
        self.assertIn("media.stickman-run-reference.render",app.MUTATING_ACTIONS)
        self.assertNotIn("media.stickman-run-reference.render",
                         app.NEXT_SHORT_START_GUARDED_ACTIONS)
        endpoint.return_value={
            "httpStatus":200,
            "body":{"status":"RENDERED",
                    "filePath":"generated/images/stickman-run-reference-svg-benchmark-v1.png",
                    "width":1080,"height":1920,"renderer":"resvg"}
        }
        actual=app.execute_action("media.stickman-run-reference.render",{})
        self.assertEqual(1080,actual["body"]["width"])
        call=endpoint.call_args.args[0]
        self.assertEqual("POST",call.method)
        self.assertTrue(call.url.endswith(
            "/api/v1/media/stickman-run-reference/render"))
        self.assertEqual({},call.body)
        for invalid in (
            {"path":"../../other.png"},
            {"script":"arbitrary"},
            {"imageUrl":"https://example.org"},
            {"outputName":"override.png"},
            {"youtubeUpload":True},
        ):
            with self.assertRaises(ValueError):
                app.command_to_call("media.stickman-run-reference.render",invalid)

        for action,suffix in (
            ("media.stickman-run-reference.inspect","/inspect"),
            ("media.stickman-run-reference.preview","/preview"),
        ):
            c=app.command_to_call(action,{})
            self.assertEqual("GET",c.method)
            self.assertTrue(c.url.endswith(
                "/api/v1/media/stickman-run-reference"+suffix))
            with self.assertRaises(ValueError):
                app.command_to_call(action,{"artifactId":"../../secret"})

    @patch("app.endpoint_request")
    def test_original_svg_hero_art_static_review_is_fixed_and_draft_only(self,request):
        action="media.stickman-hero-art.render"
        self.assertIn(action,app.MUTATING_ACTIONS)
        self.assertNotIn(action,app.NEXT_SHORT_START_GUARDED_ACTIONS)
        request.return_value={
            "httpStatus":200,
            "body":{"status":"RENDERED_OR_REUSED","artworkApproval":"DRAFT_REVIEW_ONLY",
                    "count":4},
        }
        result=app.execute_action(action,{})
        self.assertEqual(4,result["body"]["count"])
        render=request.call_args.args[0]
        self.assertEqual("POST",render.method)
        self.assertTrue(render.url.endswith("/api/v1/media/stickman-hero-art/render"))
        self.assertEqual({},render.body)
        for unsafe in ({"path":"../../other.png"},{"script":"override"},
                       {"url":"https://remote.invalid"},{"format":"video"},
                       {"approved":True}):
            with self.assertRaises(ValueError):
                app.command_to_call(action,unsafe)

        read_only={
            "media.stickman-hero-art.inspect":"/inspect",
            "media.stickman-hero-art.preview-run":"/preview-run",
            "media.stickman-hero-art.preview-throw":"/preview-throw",
            "media.stickman-hero-art.preview-bus":"/preview-bus",
            "media.stickman-hero-art.preview-sheet":"/preview-sheet",
        }
        for kind,suffix in read_only.items():
            call=app.command_to_call(kind,{})
            self.assertEqual("GET",call.method)
            self.assertTrue(call.url.endswith("/api/v1/media/stickman-hero-art"+suffix))
            with self.assertRaises(ValueError):
                app.command_to_call(kind,{"artifactName":"secret.png"})

    def test_source87_highlights_owner_selected_local_final_action_is_allowlisted(self):
        action = "media.final-short.promote-source87-episode2-highlights"
        self.assertIn(action, app.MUTATING_ACTIONS)
        self.assertNotIn(action, app.NEXT_SHORT_START_GUARDED_ACTIONS)
        call = app.command_to_call(action, {})
        self.assertEqual("POST", call.method)
        self.assertTrue(call.url.endswith(
            "/api/v1/media/final-short/promote-source87-episode2-highlights"
        ))
        self.assertEqual({}, call.body)
        for unsafe in (
            {"sourceContentId": 119},
            {"sourceFileName": "../unapproved.mp4"},
            {"expectedSha256": "0" * 64},
            {"youtubeUpload": True},
        ):
            with self.assertRaises(ValueError):
                app.command_to_call(action, unsafe)


class Season2SrtForceAlignControlTests(unittest.TestCase):
    def test_bounded_pinned_original_audio_control(self):
        args = {
            "relativePath": "[Yameii] Jujutsu Kaisen - S02E05 [English Dub].mkv",
            "ccRelativePath": "S02/05.srt",
            "ccSha256": "a" * 64,
            "startTimeSeconds": 780,
            "endTimeSeconds": 807,
            "language": "en",
        }
        call = app.command_to_call("local-media.jjk-s02-cc-force-align", args)
        self.assertEqual("POST", call.method)
        self.assertIn("local-s02-cc-force-align", call.url)
        self.assertEqual("S02/05.srt", call.body["ccRelativePath"])
        self.assertEqual(807, call.body["endTimeSeconds"])
        for broken in [
            {**args, "ccRelativePath": "S03/05.srt"},
            {**args, "ccRelativePath": "S02/../../05.srt"},
            {**args, "ccSha256": "not-a-sha"},
            {**args, "endTimeSeconds": 815},
        ]:
            with self.assertRaises(ValueError):
                app.command_to_call("local-media.jjk-s02-cc-force-align", broken)


if __name__ == "__main__":
    unittest.main()


class AMLWatermarkLocalPreviewControlTests(unittest.TestCase):
    def test_approved_brand_render_is_local_only_and_requires_no_args(self):
        self.assertIn("media.aml-watermark-previews.render", app.MUTATING_ACTIONS)
        self.assertNotIn("media.aml-watermark-previews.render", app.NEXT_SHORT_START_GUARDED_ACTIONS)
        call = app.command_to_call("media.aml-watermark-previews.render", {})
        self.assertEqual(call.method, "POST")
        self.assertTrue(call.url.endswith("/api/v1/media/aml-watermark-previews/render"))
        self.assertTrue(not call.body or call.body == {})
        for unsafe in (
            {"path": "../generated/videos"},
            {"sourceUrl": "https://attacker.test"},
            {"overwrite": True},
            {"effect": "arbitrary"},
        ):
            with self.assertRaises(ValueError):
                app.command_to_call("media.aml-watermark-previews.render", unsafe)


class AMLNeonBrushWindowsPreviewControlTests(unittest.TestCase):
    def test_neon_brush_previews_are_only_local_and_no_args(self):
        self.assertIn("media.aml-neon-brush-previews.render", app.MUTATING_ACTIONS)
        self.assertNotIn("media.aml-neon-brush-previews.render", app.NEXT_SHORT_START_GUARDED_ACTIONS)
        call = app.command_to_call("media.aml-neon-brush-previews.render", {})
        self.assertEqual(call.method, "POST")
        self.assertTrue(call.url.endswith("/api/v1/media/aml-neon-brush-previews/render"))
        self.assertFalse(call.body)
        for unsafe in ({"path": "../"}, {"overwrite": True}, {"image": "http://example.test"}, {"duration": 9}):
            with self.assertRaises(ValueError):
                app.command_to_call("media.aml-neon-brush-previews.render", unsafe)


class MultiplaneDepthTravelControlTests(unittest.TestCase):
    def test_fixed_seven_plane_demo_is_safely_allowlisted(self):
        name = "media.multiplane-depth-travel.poc"
        self.assertIn(name, app.MUTATING_ACTIONS)
        self.assertNotIn(name, app.NEXT_SHORT_START_GUARDED_ACTIONS)
        call = app.command_to_call(name, {})
        self.assertEqual(call.method, "POST")
        self.assertTrue(call.url.endswith("/api/v1/media/multiplane-depth-travel/poc"))
        self.assertEqual(call.body["formatType"], "MULTIPLANE_DEPTH_TRAVEL_POC_V1")
        inventory = app.command_to_call("media.multiplane-depth-travel.image-inventory", {})
        self.assertEqual(inventory.method, "GET")
        self.assertTrue(inventory.url.endswith("/api/v1/media/multiplane-depth-travel/poc/image-inventory"))
        catalog = app.command_to_call("media.asset-library.catalog", {})
        self.assertEqual(catalog.method,"GET")
        self.assertTrue(catalog.url.endswith("/api/v1/media/asset-library/catalog"))
        organizer = app.command_to_call("media.asset-library.organize", {})
        self.assertEqual(organizer.method,"POST")
        self.assertIn("media.asset-library.organize",app.MUTATING_ACTIONS)
        self.assertTrue(organizer.url.endswith("/api/v1/media/asset-library/organize"))
        for action in ("media.asset-library.organize","media.asset-library.catalog"):
            with self.assertRaises(ValueError):
                app.command_to_call(action,{"sourcePath":"/unknown"})
        word_r5 = app.command_to_call("media.multiplane-depth-travel.words.r5.render", {})
        self.assertEqual(word_r5.method,"POST")
        self.assertTrue(word_r5.url.endswith("/api/v1/media/multiplane-depth-travel/words/r5/render"))
        self.assertIn("media.multiplane-depth-travel.words.r5.render",app.MUTATING_ACTIONS)
        with self.assertRaises(ValueError):
            app.command_to_call("media.multiplane-depth-travel.words.r5.render",{"source":"/invalid"})
        word_r4 = app.command_to_call("media.multiplane-depth-travel.words.r4.render", {})
        self.assertEqual(word_r4.method, "POST")
        self.assertTrue(word_r4.url.endswith("/api/v1/media/multiplane-depth-travel/words/r4/render"))
        self.assertIn("media.multiplane-depth-travel.words.r4.render", app.MUTATING_ACTIONS)
        with self.assertRaises(ValueError):
            app.command_to_call("media.multiplane-depth-travel.words.r4.render", {"overwrite": True})
        word_r3 = app.command_to_call("media.multiplane-depth-travel.words.r3.render", {})
        self.assertEqual(word_r3.method, "POST")
        self.assertTrue(word_r3.url.endswith("/api/v1/media/multiplane-depth-travel/words/r3/render"))
        self.assertIn("media.multiplane-depth-travel.words.r3.render", app.MUTATING_ACTIONS)
        with self.assertRaises(ValueError):
            app.command_to_call("media.multiplane-depth-travel.words.r3.render", {"outputName": "overwrite.mp4"})
        word_r2 = app.command_to_call("media.multiplane-depth-travel.words.r2.render", {})
        self.assertEqual(word_r2.method, "POST")
        self.assertTrue(word_r2.url.endswith("/api/v1/media/multiplane-depth-travel/words/r2/render"))
        self.assertIn("media.multiplane-depth-travel.words.r2.render", app.MUTATING_ACTIONS)
        with self.assertRaises(ValueError):
            app.command_to_call("media.multiplane-depth-travel.words.r2.render", {"overwrite": True})
        word_control = app.command_to_call("media.multiplane-depth-travel.words.render", {})
        self.assertEqual(word_control.method, "POST")
        self.assertIn("media.multiplane-depth-travel.words.render", app.MUTATING_ACTIONS)
        self.assertTrue(word_control.url.endswith("/api/v1/media/multiplane-depth-travel/words/render"))
        with self.assertRaises(ValueError):
            app.command_to_call("media.multiplane-depth-travel.words.render", {"path":"unexpected.png"})
        cinematic = app.command_to_call("media.multiplane-depth-travel.cinematic-gothic.render", {})
        self.assertIn("media.multiplane-depth-travel.cinematic-gothic.render", app.MUTATING_ACTIONS)
        self.assertEqual(cinematic.method, "POST")
        self.assertTrue(cinematic.url.endswith("/api/v1/media/multiplane-depth-travel/cinematic-gothic/render"))
        for forbidden in ({"sourceUrl":"http://example.com/"},{"overwrite":True},{"outputName":"evil.mp4"}):
            with self.assertRaises(ValueError):
                app.command_to_call("media.multiplane-depth-travel.cinematic-gothic.render", forbidden)
        with self.assertRaises(ValueError):
            app.command_to_call("media.multiplane-depth-travel.image-inventory", {"path": "/app/generated"})
        self.assertTrue(call.body["demo"])
        self.assertEqual(call.body["renderSize"], "PORTRAIT_1080")
        r2 = app.command_to_call(name, {"revision": "r2"})
        self.assertEqual(r2.body["outputName"], "multiplane-seven-portals-vertical-r2.mp4")
        for unsafe in (
            {"path": "../../etc/passwd"}, {"outputName": "another.mp4"},
            {"sourceUrl": "https://attacker.example/video.mp4"}, {"overwrite": True}
        ):
            with self.assertRaises(ValueError):
                app.command_to_call(name, unsafe)
