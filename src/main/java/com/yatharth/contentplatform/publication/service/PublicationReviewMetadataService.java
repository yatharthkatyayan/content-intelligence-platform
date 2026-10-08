package com.yatharth.contentplatform.publication.service;

import com.yatharth.contentplatform.publication.dto.PublicationPrepareRequest;
import com.yatharth.contentplatform.publication.dto.PublicationResponse;
import com.yatharth.contentplatform.publication.entity.PublicationStatus;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

/**
 * Agent-triggered YouTube Studio metadata preparation for a QA-reviewed
 * unlisted upload. No public/scheduled transition is performed or permitted.
 */
@Service
@RequiredArgsConstructor
public class PublicationReviewMetadataService {

    private final PublicationService publicationService;
    private final YouTubePublicationService youTubePublicationService;

    public PublicationResponse applyToUnlisted(
            Long publicationId,
            PublicationPrepareRequest request
    ) {
        if (request == null) {
            throw new IllegalArgumentException("Review metadata is required");
        }
        if (request.publishAt() != null) {
            throw new IllegalArgumentException(
                    "Unlisted review metadata cannot schedule a publication"
            );
        }

        PublicationResponse current = publicationService.getResponse(publicationId);
        if (current.mediaJobId() == null
                || current.youtubeVideoId() == null
                || current.youtubeVideoId().isBlank()) {
            throw new IllegalStateException(
                    "A completed media-job YouTube upload is required"
            );
        }
        if (current.status() != PublicationStatus.YOUTUBE_UNLISTED
                && current.status() != PublicationStatus.READY_FOR_PUBLISHING) {
            throw new IllegalStateException(
                    "Only uploaded unlisted review copies can receive metadata"
            );
        }

        PublicationResponse prepared =
                publicationService.prepareForPublishing(publicationId, request);
        youTubePublicationService.updateUnlistedReviewMetadata(
                prepared.youtubeVideoId(),
                prepared.finalTitle(),
                prepared.finalDescription(),
                prepared.finalTags()
        );
        return publicationService.getResponse(publicationId);
    }
}
