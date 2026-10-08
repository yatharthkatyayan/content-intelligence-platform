package com.yatharth.contentplatform.publication.service;

import com.yatharth.contentplatform.publication.dto.PublicationResponse;
import com.yatharth.contentplatform.publication.entity.PublicationStatus;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import java.time.Duration;
import java.time.Instant;
import java.util.Map;

/**
 * One-media-job, user-directed YouTube scheduling.
 * Unlike the global finalization worker, this cannot select any other record.
 * Disabled when content.publication.review-schedule-media-job-id=0.
 */
@Service
@RequiredArgsConstructor
public class PublicationReviewSchedulingService {

    private final PublicationService publicationService;
    private final YouTubePublicationService youtube;

    @Value("${content.publication.review-schedule-media-job-id:0}")
    private long reviewScheduleMediaJobId;

    public PublicationResponse schedule(
            Long publicationId,
            Long mediaJobId,
            String youtubeVideoId,
            Instant publishAt
    ) {
        if (!ReviewOnlyUploadPolicy.permits(
                reviewScheduleMediaJobId, mediaJobId
        )) {
            throw new IllegalStateException(
                    "This media job is not authorized for YouTube scheduling"
            );
        }
        if (publicationId == null || youtubeVideoId == null
                || youtubeVideoId.isBlank() || publishAt == null) {
            throw new IllegalArgumentException(
                    "Expected publication, video and schedule are required"
            );
        }
        Instant now = Instant.now();
        if (publishAt.isBefore(now.plus(Duration.ofMinutes(10)))
                || publishAt.isAfter(now.plus(Duration.ofDays(30)))) {
            throw new IllegalArgumentException(
                    "Scheduled time must be 10 minutes to 30 days in the future"
            );
        }

        PublicationResponse current = publicationService.getResponse(publicationId);
        if (current.status() != PublicationStatus.READY_FOR_PUBLISHING
                || !mediaJobId.equals(current.mediaJobId())
                || !youtubeVideoId.equals(current.youtubeVideoId())
                || !"unlisted".equalsIgnoreCase(current.privacyStatus())
                || current.approvedAt() != null
                || current.scheduledAt() != null
                || current.publishedAt() != null
                || current.finalTitle() == null
                || current.finalTitle().isBlank()) {
            throw new IllegalStateException(
                    "Requested video is not the exact ready unlisted review"
            );
        }

        YouTubePublicationService.ScheduledReviewState state =
                youtube.schedulePrivateReview(youtubeVideoId, publishAt);
        if (!"private".equalsIgnoreCase(state.privacyStatus())
                || !publishAt.equals(state.publishAt())) {
            throw new IllegalStateException(
                    "Google did not confirm the exact requested schedule"
            );
        }

        return publicationService.markUserScheduledReview(
                publicationId, mediaJobId, youtubeVideoId, publishAt
        );
    }

    /** Read-only external verification. No scope permit needed to inspect. */
    public Map<String, Object> liveStatus(Long publicationId) {
        PublicationResponse publication = publicationService.getResponse(publicationId);
        if (publication.youtubeVideoId() == null
                || publication.youtubeVideoId().isBlank()) {
            throw new IllegalStateException("Publication has no YouTube video");
        }
        var state = youtube.getScheduledReviewState(publication.youtubeVideoId());
        return java.util.Collections.unmodifiableMap(
                new java.util.HashMap<String, Object>() {{
                    put("publicationId", publication.id());
                    put("mediaJobId", publication.mediaJobId());
                    put("youtubeVideoId", publication.youtubeVideoId());
                    put("platformStatus", publication.status().name());
                    put("privacyStatus", state.privacyStatus());
                    put("publishAt", state.publishAt());
                    put("uploadStatus", state.uploadStatus());
                }}
        );
    }
}
