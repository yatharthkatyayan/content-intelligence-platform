package com.yatharth.contentplatform.publication.service;

import com.yatharth.contentplatform.content.video.media.MediaProcessingJobRepository;
import com.yatharth.contentplatform.content.video.repository.VideoRepository;
import com.yatharth.contentplatform.publication.repository.PublicationRepository;
import com.yatharth.contentplatform.youtube.auth.YouTubeOAuthService;
import org.junit.jupiter.api.Test;
import org.springframework.test.util.ReflectionTestUtils;

import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.Mockito.*;

class YouTubeReadOnlyPublicationGuardTests {

    @Test
    void publicationServiceRejectsNewQueueEntriesWhenWritesDisabled() {
        PublicationService service =
                new PublicationService(
                        mock(PublicationRepository.class),
                        mock(VideoRepository.class),
                        mock(MediaProcessingJobRepository.class)
                );

        ReflectionTestUtils.setField(
                service,
                "youtubeWriteEnabled",
                false
        );

        assertThatThrownBy(
                () -> service.createForMediaJob(28L)
        )
                .isInstanceOf(IllegalStateException.class)
                .hasMessageContaining(
                        "publication writes are disabled"
                );
    }

    @Test
    void youtubeWriterRejectsUploadBeforeTouchingOAuth() {
        YouTubeOAuthService oauth =
                mock(YouTubeOAuthService.class);

        YouTubePublicationService service =
                new YouTubePublicationService(oauth);

        ReflectionTestUtils.setField(
                service,
                "youtubeWriteEnabled",
                false
        );

        assertThatThrownBy(
                () -> service.uploadUnlisted(
                        new PublicationUploadWork(
                                1L,
                                "missing.mp4",
                                "Review"
                        )
                )
        )
                .isInstanceOf(IllegalStateException.class)
                .hasMessageContaining(
                        "publication writes are disabled"
                );

        verifyNoInteractions(oauth);
    }

    @Test
    void queueProcessorDoesNothingWhenWritesDisabled() {
        PublicationService publicationService =
                mock(PublicationService.class);
        YouTubePublicationService youtubeService =
                mock(YouTubePublicationService.class);

        PublicationQueueProcessor processor =
                new PublicationQueueProcessor(
                        publicationService,
                        youtubeService
                );

        ReflectionTestUtils.setField(
                processor,
                "youtubeWriteEnabled",
                false
        );

        processor.processQueue();

        verifyNoInteractions(
                publicationService,
                youtubeService
        );
    }
}
