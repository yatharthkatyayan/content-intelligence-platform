package com.yatharth.contentplatform.publication.dto;

import com.yatharth.contentplatform.publication.entity.Publication;
import com.yatharth.contentplatform.publication.entity.PublicationStatus;

import java.time.Instant;
import java.util.Arrays;
import java.util.List;

public record PublicationResponse(
        Long id,
        Long videoId,
        Long mediaJobId,
        Long sourceContentId,
        String candidateKey,
        String targetLabel,
        String filePath,
        PublicationStatus status,
        String youtubeVideoId,
        String youtubeUrl,
        String privacyStatus,
        String finalTitle,
        String finalDescription,
        List<String> finalTags,
        Instant proposedPublishAt,
        Integer retryCount,
        Instant nextAttemptAt,
        String errorMessage,
        Instant queuedAt,
        Instant uploadedAt,
        Instant approvedAt,
        Instant scheduledAt,
        Instant publishedAt,
        Instant createdAt,
        Instant updatedAt
) {

    public static PublicationResponse from(
            Publication publication
    ) {
        Long videoId =
                publication.getVideo() == null
                        ? null
                        : publication.getVideo().getId();

        Long mediaJobId =
                publication.getMediaJob() == null
                        ? null
                        : publication.getMediaJob().getId();

        Long sourceContentId =
                publication.getMediaJob() == null
                        ? null
                        : publication.getMediaJob().getSourceContentId();

        String candidateKey =
                publication.getMediaJob() == null
                        ? null
                        : publication.getMediaJob().getCandidateKey();

        return new PublicationResponse(
                publication.getId(),
                videoId,
                mediaJobId,
                sourceContentId,
                candidateKey,
                publication.resolveTargetLabel(),
                publication.resolveFilePath(),
                publication.getStatus(),
                publication.getYoutubeVideoId(),
                publication.getYoutubeUrl(),
                publication.getPrivacyStatus(),
                publication.getFinalTitle(),
                publication.getFinalDescription(),
                parseTags(publication.getFinalTags()),
                publication.getProposedPublishAt(),
                publication.getRetryCount(),
                publication.getNextAttemptAt(),
                publication.getErrorMessage(),
                publication.getQueuedAt(),
                publication.getUploadedAt(),
                publication.getApprovedAt(),
                publication.getScheduledAt(),
                publication.getPublishedAt(),
                publication.getCreatedAt(),
                publication.getUpdatedAt()
        );
    }

    private static List<String> parseTags(String value) {
        if (value == null || value.isBlank()) {
            return List.of();
        }

        return Arrays.stream(value.split("\\R"))
                .map(String::trim)
                .filter(tag -> !tag.isBlank())
                .toList();
    }
}
