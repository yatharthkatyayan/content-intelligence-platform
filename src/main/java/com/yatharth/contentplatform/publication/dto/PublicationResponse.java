package com.yatharth.contentplatform.publication.dto;

import com.yatharth.contentplatform.publication.entity.Publication;
import com.yatharth.contentplatform.publication.entity.PublicationStatus;

import java.time.Instant;

public record PublicationResponse(
        Long id,
        Long videoId,
        PublicationStatus status,
        String youtubeVideoId,
        String youtubeUrl,
        String privacyStatus,
        String errorMessage,
        Instant createdAt,
        Instant updatedAt
) {

    public static PublicationResponse from(
            Publication publication
    ) {

        return new PublicationResponse(
                publication.getId(),
                publication.getVideo().getId(),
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