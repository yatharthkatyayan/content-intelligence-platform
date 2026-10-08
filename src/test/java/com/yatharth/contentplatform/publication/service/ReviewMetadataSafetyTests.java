package com.yatharth.contentplatform.publication.service;

import com.yatharth.contentplatform.publication.dto.PublicationPrepareRequest;
import org.junit.jupiter.api.Test;

import java.time.Instant;
import java.util.List;

import static org.assertj.core.api.Assertions.assertThatCode;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verifyNoInteractions;

class ReviewMetadataSafetyTests {

    @Test
    void unlistedAndPrivateArePermittedButPublicAndUnknownAreRejected() {
        assertThatCode(
                () -> YouTubePublicationService
                        .requireNonPublicReviewVisibility("unlisted")
        ).doesNotThrowAnyException();

        assertThatCode(
                () -> YouTubePublicationService
                        .requireNonPublicReviewVisibility("private")
        ).doesNotThrowAnyException();

        for (String visibility : new String[]{"public", "", "unknown", null}) {
            assertThatThrownBy(
                    () -> YouTubePublicationService
                            .requireNonPublicReviewVisibility(visibility)
            ).isInstanceOf(IllegalStateException.class)
                    .hasMessageContaining("unlisted or private");
        }
    }

    @Test
    void scheduledMetadataIsRejectedBeforeAnyPublicationOrYoutubeWrites() {
        PublicationService publications = mock(PublicationService.class);
        YouTubePublicationService youtube = mock(YouTubePublicationService.class);
        PublicationReviewMetadataService service =
                new PublicationReviewMetadataService(publications, youtube);

        assertThatThrownBy(() -> service.applyToUnlisted(
                20L,
                new PublicationPrepareRequest(
                        "Naoya Thought Maki Was No Toji",
                        "Review copy",
                        List.of("Maki", "JJK"),
                        Instant.parse("2026-10-09T12:00:00Z")
                )
        )).isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("cannot schedule");

        verifyNoInteractions(publications, youtube);
    }
}
