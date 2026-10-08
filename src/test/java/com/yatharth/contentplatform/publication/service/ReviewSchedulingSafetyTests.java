package com.yatharth.contentplatform.publication.service;

import com.yatharth.contentplatform.publication.dto.PublicationResponse;
import com.yatharth.contentplatform.publication.entity.PublicationStatus;
import org.junit.jupiter.api.Test;
import org.springframework.test.util.ReflectionTestUtils;

import java.time.Instant;

import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.Mockito.*;

class ReviewSchedulingSafetyTests {

    @Test
    void disabledPermitRejectsBeforeCallingExternalYouTubeApi() {
        PublicationService repository = mock(PublicationService.class);
        YouTubePublicationService youtube = mock(YouTubePublicationService.class);
        var service = new PublicationReviewSchedulingService(repository, youtube);
        ReflectionTestUtils.setField(
                service, "reviewScheduleMediaJobId", 0L
        );

        assertThatThrownBy(() -> service.schedule(
                20L, 36L, "B2XHz2aLbdE", Instant.now().plusSeconds(3600)
        )).isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("not authorized");
        verifyNoInteractions(repository, youtube);
    }

    @Test
    void permitRejectsAnyOtherMediaJobWithoutCheckingRemote() {
        var repo = mock(PublicationService.class);
        var youtube = mock(YouTubePublicationService.class);
        var service = new PublicationReviewSchedulingService(repo, youtube);
        ReflectionTestUtils.setField(
                service, "reviewScheduleMediaJobId", 36L
        );

        assertThatThrownBy(() -> service.schedule(
                20L, 35L, "B2XHz2aLbdE", Instant.now().plusSeconds(3600)
        )).isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("not authorized");
        verifyNoInteractions(repo, youtube);
    }

    @Test
    void neverSchedulePastOrImmediateDatesThatGoogleWouldPublishImmediately() {
        var repo = mock(PublicationService.class);
        var youtube = mock(YouTubePublicationService.class);
        var service = new PublicationReviewSchedulingService(repo, youtube);
        ReflectionTestUtils.setField(
                service, "reviewScheduleMediaJobId", 36L
        );

        for (int seconds : new int[]{-100, 0, 60, 300}) {
            Instant target = Instant.now().plusSeconds(seconds);
            assertThatThrownBy(() -> service.schedule(
                    20L, 36L, "B2XHz2aLbdE", target
            )).isInstanceOf(IllegalArgumentException.class)
                    .hasMessageContaining("10 minutes");
        }
        verifyNoInteractions(repo, youtube);
    }

    @Test
    void exactVideoMismatchCannotScheduleAnUnrelatedUpload() {
        var repo = mock(PublicationService.class);
        var youtube = mock(YouTubePublicationService.class);
        var service = new PublicationReviewSchedulingService(repo, youtube);
        ReflectionTestUtils.setField(
                service, "reviewScheduleMediaJobId", 36L
        );

        PublicationResponse review = mock(PublicationResponse.class);
        when(review.status()).thenReturn(PublicationStatus.READY_FOR_PUBLISHING);
        when(review.mediaJobId()).thenReturn(36L);
        when(review.youtubeVideoId()).thenReturn("B2XHz2aLbdE");
        when(review.privacyStatus()).thenReturn("unlisted");
        when(repo.getResponse(20L)).thenReturn(review);

        assertThatThrownBy(() -> service.schedule(
                20L, 36L, "DIFFERENT_VIDEO", Instant.now().plusSeconds(3600)
        )).isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("exact ready unlisted review");
        verifyNoInteractions(youtube);
    }
}
