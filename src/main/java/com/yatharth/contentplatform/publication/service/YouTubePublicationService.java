package com.yatharth.contentplatform.publication.service;

import com.google.api.client.http.InputStreamContent;
import com.google.api.client.util.DateTime;
import com.google.api.services.youtube.YouTube;
import com.google.api.services.youtube.model.Video;
import com.google.api.services.youtube.model.VideoSnippet;
import com.yatharth.contentplatform.youtube.auth.YouTubeOAuthService;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Instant;
import java.util.List;

@Service
@RequiredArgsConstructor
public class YouTubePublicationService {

    private static final String CATEGORY_ENTERTAINMENT = "24";

    private final YouTubeOAuthService youTubeOAuthService;

    @Value("${content.publication.youtube-write-enabled:false}")
    private boolean youtubeWriteEnabled;

    @Value("${content.publication.review-only-media-job-id:0}")
    private long reviewOnlyMediaJobId;

    public UnlistedUploadResult uploadUnlisted(
            PublicationUploadWork work
    ) {
        if (work == null) {
            throw new IllegalArgumentException("Upload work is required");
        }
        if (!youtubeWriteEnabled
                && !ReviewOnlyUploadPolicy.permits(
                        reviewOnlyMediaJobId, work.mediaJobId())) {
            requireWriteEnabled();
        }
        Path videoPath =
                Path.of(work.filePath())
                        .toAbsolutePath()
                        .normalize();

        if (!Files.exists(videoPath)
                || !Files.isRegularFile(videoPath)) {
            throw new IllegalStateException(
                    "Video file not found: " + videoPath
            );
        }

        try {
            YouTube youtube =
                    youTubeOAuthService.getYouTubeClient();

            Video youtubeVideo = new Video();

            VideoSnippet snippet = new VideoSnippet();
            snippet.setTitle(work.placeholderTitle());
            snippet.setDescription(
                    "Unlisted review copy for Anime Moment Lab. "
                            + "Final title, description, tags, and publish time "
                            + "are applied only after approval."
            );
            snippet.setCategoryId(CATEGORY_ENTERTAINMENT);
            snippet.setTags(
                    List.of(
                            "anime",
                            "shorts"
                    )
            );

            youtubeVideo.setSnippet(snippet);

            com.google.api.services.youtube.model.VideoStatus
                    youtubeStatus =
                    new com.google.api.services.youtube.model.VideoStatus();

            youtubeStatus.setPrivacyStatus("unlisted");
            youtubeVideo.setStatus(youtubeStatus);

            Video uploadedVideo;

            try (InputStream inputStream =
                         Files.newInputStream(videoPath)) {

                InputStreamContent mediaContent =
                        new InputStreamContent(
                                "video/mp4",
                                inputStream
                        );

                mediaContent.setLength(
                        Files.size(videoPath)
                );

                YouTube.Videos.Insert request =
                        youtube.videos()
                                .insert(
                                        List.of("snippet", "status"),
                                        youtubeVideo,
                                        mediaContent
                                );

                uploadedVideo = request.execute();
            }

            if (uploadedVideo == null
                    || uploadedVideo.getId() == null
                    || uploadedVideo.getId().isBlank()) {
                throw new IllegalStateException(
                        "YouTube upload completed without a video ID"
                );
            }

            String youtubeVideoId = uploadedVideo.getId();

            return new UnlistedUploadResult(
                    youtubeVideoId,
                    "https://www.youtube.com/watch?v="
                            + youtubeVideoId
            );

        } catch (Exception exception) {
            throw new IllegalStateException(
                    "YouTube unlisted upload failed: "
                            + rootMessage(exception),
                    exception
            );
        }
    }

    /**
     * Update only the YouTube snippet of an already-uploaded review video.
     * Video status/visibility is never included in videos.update(part=snippet),
     * and both pre/post inspections must remain non-public.
     */
    public void updateUnlistedReviewMetadata(
            String youtubeVideoId,
            String title,
            String description,
            List<String> tags
    ) {
        if (youtubeVideoId == null || youtubeVideoId.isBlank()) {
            throw new IllegalArgumentException("YouTube video ID is required");
        }
        if (title == null || title.isBlank()) {
            throw new IllegalArgumentException("Review title is required");
        }

        try {
            String beforePrivacy = getPrivacyStatus(youtubeVideoId);
            requireNonPublicReviewVisibility(beforePrivacy);

            YouTube youtube = youTubeOAuthService.getYouTubeClient();
            var response = youtube.videos()
                    .list(List.of("snippet"))
                    .setId(List.of(youtubeVideoId))
                    .execute();
            if (response.getItems() == null || response.getItems().isEmpty()) {
                throw new IllegalStateException(
                        "YouTube video not found: " + youtubeVideoId
                );
            }

            Video video = response.getItems().getFirst();
            VideoSnippet snippet = video.getSnippet();
            if (snippet == null) {
                snippet = new VideoSnippet();
                video.setSnippet(snippet);
            }
            snippet.setTitle(title.trim());
            snippet.setDescription(description == null ? "" : description.trim());
            snippet.setTags(tags == null ? List.of() : tags);
            snippet.setCategoryId(CATEGORY_ENTERTAINMENT);

            // Do not include "status": the platform cannot make it public here.
            Video updated = youtube.videos()
                    .update(List.of("snippet"), video)
                    .execute();
            if (updated == null || updated.getId() == null) {
                throw new IllegalStateException(
                        "Unlisted YouTube metadata update returned no video"
                );
            }
            requireNonPublicReviewVisibility(getPrivacyStatus(youtubeVideoId));

        } catch (Exception exception) {
            throw new IllegalStateException(
                    "Unable to update unlisted review metadata: "
                            + rootMessage(exception),
                    exception
            );
        }
    }

    static void requireNonPublicReviewVisibility(String privacyStatus) {
        if (!"unlisted".equalsIgnoreCase(privacyStatus)
                && !"private".equalsIgnoreCase(privacyStatus)) {
            throw new IllegalStateException(
                    "Review metadata can only be changed while the YouTube "
                            + "video is unlisted or private"
            );
        }
    }

    /**
     * A focused, user-authorized scheduling operation on an existing review
     * video. Setting publishAt requires privacyStatus=private. Never use
     * the global publish/finalization worker for this operation.
     */
    public ScheduledReviewState schedulePrivateReview(
            String youtubeVideoId,
            Instant publishAt
    ) {
        if (youtubeVideoId == null || youtubeVideoId.isBlank()
                || publishAt == null
                || !publishAt.isAfter(Instant.now().plusSeconds(600))) {
            throw new IllegalArgumentException(
                    "Scheduling requires a video ID and a future time "
                            + "more than ten minutes away"
            );
        }
        try {
            YouTube youtube = youTubeOAuthService.getYouTubeClient();
            var response = youtube.videos()
                    .list(List.of("status"))
                    .setId(List.of(youtubeVideoId))
                    .execute();
            if (response.getItems() == null
                    || response.getItems().isEmpty()) {
                throw new IllegalStateException(
                        "YouTube review video not found"
                );
            }

            Video video = response.getItems().getFirst();
            var status = video.getStatus();
            if (status == null
                    || !"unlisted".equalsIgnoreCase(status.getPrivacyStatus())) {
                throw new IllegalStateException(
                        "Scheduling requires an existing unlisted review video"
                );
            }
            if (status.getPublishAt() != null) {
                throw new IllegalStateException(
                        "YouTube video already has a publication schedule"
                );
            }

            status.setPrivacyStatus("private");
            status.setPublishAt(new DateTime(publishAt.toEpochMilli()));
            video.setStatus(status);
            youtube.videos()
                    .update(List.of("status"), video)
                    .execute();

            ScheduledReviewState after = getScheduledReviewState(youtubeVideoId);
            if (!"private".equalsIgnoreCase(after.privacyStatus())
                    || !publishAt.equals(after.publishAt())) {
                throw new IllegalStateException(
                        "YouTube did not confirm the requested private "
                                + "publishAt schedule"
                );
            }
            return after;
        } catch (Exception exception) {
            throw new IllegalStateException(
                    "YouTube review scheduling failed: "
                            + rootMessage(exception),
                    exception
            );
        }
    }

    public ScheduledReviewState getScheduledReviewState(
            String youtubeVideoId
    ) {
        if (youtubeVideoId == null || youtubeVideoId.isBlank()) {
            throw new IllegalArgumentException("YouTube video ID required");
        }
        try {
            YouTube youtube = youTubeOAuthService.getYouTubeClient();
            var response = youtube.videos()
                    .list(List.of("status"))
                    .setId(List.of(youtubeVideoId))
                    .execute();
            if (response.getItems() == null
                    || response.getItems().isEmpty()) {
                throw new IllegalStateException(
                        "YouTube video not found"
                );
            }
            var status = response.getItems().getFirst().getStatus();
            Instant publishedAt = status.getPublishAt() == null
                    ? null
                    : Instant.ofEpochMilli(status.getPublishAt().getValue());
            return new ScheduledReviewState(
                    status.getPrivacyStatus(),
                    publishedAt,
                    status.getUploadStatus()
            );
        } catch (Exception exception) {
            throw new IllegalStateException(
                    "Unable to check YouTube review schedule: "
                            + rootMessage(exception),
                    exception
            );
        }
    }

    public record ScheduledReviewState(
            String privacyStatus,
            Instant publishAt,
            String uploadStatus
    ) {
    }

    public FinalizeResult finalizePublication(
            PublicationFinalizeWork work
    ) {
        requireWriteEnabled();
        if (work.youtubeVideoId() == null
                || work.youtubeVideoId().isBlank()) {
            throw new IllegalArgumentException(
                    "YouTube video ID is required"
            );
        }

        try {
            YouTube youtube =
                    youTubeOAuthService.getYouTubeClient();

            var existingResponse =
                    youtube.videos()
                            .list(List.of("snippet", "status"))
                            .setId(List.of(work.youtubeVideoId()))
                            .execute();

            if (existingResponse.getItems() == null
                    || existingResponse.getItems().isEmpty()) {
                throw new IllegalStateException(
                        "YouTube video not found: "
                                + work.youtubeVideoId()
                );
            }

            Video video =
                    existingResponse.getItems().getFirst();

            VideoSnippet snippet = video.getSnippet();

            if (snippet == null) {
                snippet = new VideoSnippet();
                video.setSnippet(snippet);
            }

            snippet.setTitle(work.title());
            snippet.setDescription(
                    work.description() == null
                            ? ""
                            : work.description()
            );
            snippet.setCategoryId(CATEGORY_ENTERTAINMENT);
            snippet.setTags(
                    work.tags() == null
                            ? List.of()
                            : work.tags()
            );

            com.google.api.services.youtube.model.VideoStatus
                    status = video.getStatus();

            if (status == null) {
                status =
                        new com.google.api.services.youtube.model.VideoStatus();
                video.setStatus(status);
            }

            Instant publishAt = work.publishAt();

            boolean scheduled =
                    publishAt != null
                            && publishAt.isAfter(
                                    Instant.now().plusSeconds(30)
                            );

            if (scheduled) {
                status.setPrivacyStatus("private");
                status.setPublishAt(
                        new DateTime(
                                publishAt.toEpochMilli()
                        )
                );
            } else {
                status.setPrivacyStatus("public");
                status.setPublishAt(null);
            }

            video.setStatus(status);

            Video updated =
                    youtube.videos()
                            .update(
                                    List.of("snippet", "status"),
                                    video
                            )
                            .execute();

            if (updated == null) {
                throw new IllegalStateException(
                        "YouTube metadata update returned no video"
                );
            }

            return new FinalizeResult(
                    scheduled,
                    scheduled ? "private" : "public"
            );

        } catch (Exception exception) {
            throw new IllegalStateException(
                    "YouTube final publication update failed: "
                            + rootMessage(exception),
                    exception
            );
        }
    }

    public YouTubeVideoState getVideoState(
            String youtubeVideoId
    ) {
        try {
            YouTube youtube =
                    youTubeOAuthService.getYouTubeClient();

            var response =
                    youtube.videos()
                            .list(List.of("status"))
                            .setId(List.of(youtubeVideoId))
                            .execute();

            if (response.getItems() == null
                    || response.getItems().isEmpty()) {
                throw new IllegalStateException(
                        "YouTube video not found: "
                                + youtubeVideoId
                );
            }

            var status =
                    response.getItems()
                            .getFirst()
                            .getStatus();

            return new YouTubeVideoState(
                    status.getUploadStatus(),
                    status.getPrivacyStatus(),
                    status.getFailureReason(),
                    status.getRejectionReason()
            );

        } catch (Exception exception) {
            throw new IllegalStateException(
                    "Failed to read YouTube video status: "
                            + rootMessage(exception),
                    exception
            );
        }
    }

    public String getPrivacyStatus(String youtubeVideoId) {
        return getVideoState(
                youtubeVideoId
        ).privacyStatus();
    }

    private void requireWriteEnabled() {
        if (!youtubeWriteEnabled) {
            throw new IllegalStateException(
                    "YouTube publication writes are disabled during "
                            + "quality-validation mode"
            );
        }
    }

    private String rootMessage(Throwable throwable) {
        Throwable current = throwable;

        while (current.getCause() != null
                && current.getCause() != current) {
            current = current.getCause();
        }

        String message = current.getMessage();

        return message == null || message.isBlank()
                ? current.getClass().getSimpleName()
                : message;
    }

    public record UnlistedUploadResult(
            String youtubeVideoId,
            String youtubeUrl
    ) {
    }

    public record FinalizeResult(
            boolean scheduled,
            String privacyStatus
    ) {
    }

    public record YouTubeVideoState(
            String uploadStatus,
            String privacyStatus,
            String failureReason,
            String rejectionReason
    ) {
    }
}
