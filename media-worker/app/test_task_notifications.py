import json
import unittest
from unittest.mock import MagicMock, patch

from app import main


class MediaTaskNotificationTests(unittest.TestCase):

    def test_complete_media_task_posts_elapsed_task_event(self):
        response = MagicMock()
        response.read.return_value = b"{}"
        response.__enter__.return_value = response
        response.__exit__.return_value = False

        with (
            patch.object(
                main,
                "PLATFORM_NOTIFICATION_URL",
                "http://content-api:8080/api/v1/notifications/events",
            ),
            patch.object(main, "urlopen", return_value=response) as urlopen_mock,
            patch.object(
                main.PLATFORM_NOTIFICATION_EXECUTOR,
                "submit",
                side_effect=lambda fn, *args: fn(*args),
            ),
            patch.object(main.time, "monotonic", side_effect=[10.0, 14.25]),
        ):
            task_id, started_at = main.start_media_task(
                "CREATIVE_RENDER",
                source="JJK/episode.mkv",
            )
            main.complete_media_task(
                task_id,
                "CREATIVE_RENDER",
                started_at,
                outputName="short.mp4",
            )

        self.assertEqual(2, urlopen_mock.call_count)

        complete_request = urlopen_mock.call_args_list[1].args[0]
        payload = json.loads(
            complete_request.data.decode("utf-8")
        )

        self.assertEqual("TASK", payload["notificationKind"])
        self.assertEqual("media-worker", payload["sourceSystem"])
        self.assertEqual(
            "CREATIVE_RENDER",
            payload["taskType"],
        )
        self.assertEqual("COMPLETED", payload["taskStatus"])
        self.assertEqual(4.25, payload["elapsedSeconds"])
        self.assertEqual(
            "short.mp4",
            payload["message"],
        )

    def test_notification_enqueue_is_non_blocking(self):
        with (
            patch.object(
                main,
                "PLATFORM_NOTIFICATION_URL",
                "http://content-api:8080/api/v1/notifications/events",
            ),
            patch.object(
                main.PLATFORM_NOTIFICATION_EXECUTOR,
                "submit",
            ) as submit_mock,
            patch.object(main, "urlopen") as urlopen_mock,
        ):
            main._notify_platform_task(
                "task-async",
                "CREATIVE_RENDER",
                "STARTED",
                outputName="short.mp4",
            )

        submit_mock.assert_called_once()
        urlopen_mock.assert_not_called()

    def test_routine_discovery_tasks_do_not_notify(self):
        with (
            patch.object(
                main,
                "PLATFORM_NOTIFICATION_URL",
                "http://content-api:8080/api/v1/notifications/events",
            ),
            patch.object(main, "urlopen") as urlopen_mock,
            patch.object(
                main.PLATFORM_NOTIFICATION_EXECUTOR,
                "submit",
            ) as submit_mock,
        ):
            main._notify_platform_task(
                "inspect-1",
                "LOCAL_EPISODE_INSPECT",
                "COMPLETED",
                0.5,
                source="JJK/episode.mkv",
            )
            main._notify_platform_task(
                "proxy-1",
                "ANIME_ANALYSIS_PROXY",
                "COMPLETED",
                8.0,
                artifactId="anime-analysis-test.mp4",
            )
            main._notify_platform_task(
                "artifacts-1",
                "REVIEW_ARTIFACT_LIST",
                "COMPLETED",
                0.5,
                artifactType="ANALYSIS_PROXY",
            )
            main._notify_platform_task(
                "window-1",
                "WHISPERX_WINDOW",
                "COMPLETED",
                1.2,
                source="JJK/episode.mkv",
            )
            main._notify_platform_task(
                "full-transcript-1",
                "WHISPERX_FULL_EPISODE",
                "COMPLETED",
                42.0,
                source="JJK/episode.mkv",
            )
            main._notify_platform_task(
                "frames-1",
                "REVIEW_ARTIFACT_FRAMES",
                "COMPLETED",
                0.8,
                artifactType="ANALYSIS_PROXY",
            )

        urlopen_mock.assert_not_called()
        submit_mock.assert_not_called()

    def test_notification_callback_failure_never_fails_media_task(self):
        with (
            patch.object(
                main,
                "PLATFORM_NOTIFICATION_URL",
                "http://content-api:8080/api/v1/notifications/events",
            ),
            patch.object(
                main,
                "urlopen",
                side_effect=OSError("platform unavailable"),
            ),
            patch.object(
                main.PLATFORM_NOTIFICATION_EXECUTOR,
                "submit",
                side_effect=lambda fn, *args: fn(*args),
            ),
            patch.object(main.time, "sleep"),
        ):
            main._notify_platform_task(
                "task-1",
                "CREATIVE_RENDER",
                "COMPLETED",
                42.0,
                outputName="short.mp4",
            )


if __name__ == "__main__":
    unittest.main()
