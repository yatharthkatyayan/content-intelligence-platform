package com.yatharth.contentplatform.content.admin.dto;

import com.yatharth.contentplatform.publication.entity.Publication;
import com.yatharth.contentplatform.publication.entity.PublicationStatus;

import java.time.Instant;

public record AdminPublicationResponse(
        Long id,
        Long videoId,
        String videoTitle,
        Long ideaId,
        String ideaTitle,
        PublicationStatus status,
        String youtubeVideoId,
        String youtubeUrl,
        String privacyStatus,
        String errorMessage,
        Instant createdAt,
        Instant updatedAt
) {

    public static AdminPublicationResponse from(Publication publication) {
        return new AdminPublicationResponse(
                publication.getId(),
                publication.getVideo().getId(),
                publication.getVideo().getTitle(),
                publication.getVideo().getIdea().getId(),
                publication.getVideo().getIdea().getTitle(),
                publication.getStatus(),
                publication.getYoutubeVideoId(),
                publication.getYoutubeUrl(),
                publication.getPrivacyStatus(),
                publication.getErrorMessage(),
                publication.getCreatedAt(),
                publication.getUpdatedAt()
        );
    }
}