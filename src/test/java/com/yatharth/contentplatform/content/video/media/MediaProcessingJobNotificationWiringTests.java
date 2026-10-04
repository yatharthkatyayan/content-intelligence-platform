package com.yatharth.contentplatform.content.video.media;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.content.pipeline.ContentProductionJobRepository;
import com.yatharth.contentplatform.content.video.media.notification.MediaJobNotificationOutboxService;
import com.yatharth.contentplatform.content.video.media.artifact.RenderedShortArtifactService;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import org.junit.jupiter.api.Test;

import java.util.Optional;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.Mockito.*;

class MediaProcessingJobNotificationWiringTests {

    @Test
    void completedTransitionIsWrittenToNotificationOutbox() {
        MediaProcessingJobRepository repository =
                mock(MediaProcessingJobRepository.class);
        MediaJobNotificationOutboxService outbox =
                mock(MediaJobNotificationOutboxService.class);
        RenderedShortArtifactService renderedArtifact =
                mock(RenderedShortArtifactService.class);

        MediaProcessingJob job = new MediaProcessingJob();
        job.setId(501L);
        job.setJobType(MediaProcessingJobType.CREATIVE_RENDER);
        job.setSourceContentId(86L);
        job.setStatus(MediaProcessingJobStatus.PROCESSING);
        job.setRetryCount(0);

        when(repository.findById(501L))
                .thenReturn(Optional.of(job));
        when(repository.save(job)).thenReturn(job);

        MediaProcessingJobService service =
                new MediaProcessingJobService(
                        repository,
                        mock(ContentProductionJobRepository.class),
                        mock(SourceContentRepository.class),
                        new MediaRetryProperties(3, 10),
                        new ObjectMapper(),
                        outbox,
                        renderedArtifact
                );

        service.complete(
                501L,
                "generated/videos/candidate.mp4",
                90
        );

        assertThat(job.getStatus())
                .isEqualTo(MediaProcessingJobStatus.COMPLETED);
        verify(outbox).recordStatusTransition(
                job,
                MediaProcessingJobStatus.PROCESSING
        );
        verify(renderedArtifact).queueForCompletedJob(job);
    }
}
