package com.yatharth.contentplatform.content.admin.dto;

import com.yatharth.contentplatform.publication.entity.Publication;
import com.yatharth.contentplatform.publication.entity.PublicationStatus;

import java.time.Instant;

public record AdminPublicationResponse(
        Long id,
        Long videoId,
        Long mediaJobId,
        Long sourceContentId,
        String candidateKey,
        String videoTitle,
        String filePath,
        Long ideaId,
        String ideaTitle,
        PublicationStatus status,
        String youtubeVideoId,
        String youtubeUrl,
        String privacyStatus,
        String finalTitle,
        Instant proposedPublishAt,
        Integer retryCount,
        String errorMessage,
        Instant createdAt,
        Instant updatedAt
) {

    public static AdminPublicationResponse from(Publication publication) {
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

        Long ideaId =
                publication.getVideo() == null
                        ? null
                        : publication.getVideo().getIdea().getId();

        String ideaTitle =
                publication.getVideo() == null
                        ? null
                        : publication.getVideo().getIdea().getTitle();

        return new AdminPublicationResponse(
                publication.getId(),
                videoId,
                mediaJobId,
                sourceContentId,
                candidateKey,
                publication.resolveTargetLabel(),
                publication.resolveFilePath(),
                ideaId,
                ideaTitle,
                publication.getStatus(),
                publication.getYoutubeVideoId(),
                publication.getYoutubeUrl(),
                publication.getPrivacyStatus(),
                publication.getFinalTitle(),
                publication.getProposedPublishAt(),
                publication.getRetryCount(),
                publication.getErrorMessage(),
                publication.getCreatedAt(),
                publication.getUpdatedAt()
        );
    }
}
