package com.yatharth.contentplatform.content.video.media;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.content.moment.creative.CreativeScene;
import com.yatharth.contentplatform.content.moment.render.CreativeRenderRequest;
import com.yatharth.contentplatform.content.pipeline.ContentProductionJobRepository;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import org.junit.jupiter.api.Test;

import java.util.List;
import java.util.Optional;
import java.util.concurrent.atomic.AtomicReference;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

class MediaProcessingJobServiceTests {

    @Test
    void creativeEnqueueIsIdempotentAndPersistsSerializedRequest() {
        MediaProcessingJobRepository repository =
                mock(MediaProcessingJobRepository.class);
        ContentProductionJobRepository productionRepository =
                mock(ContentProductionJobRepository.class);
        SourceContentRepository sourceContentRepository =
                mock(SourceContentRepository.class);

        when(sourceContentRepository.findByIdForUpdate(85L))
                .thenReturn(Optional.of(new SourceContent()));

        AtomicReference<MediaProcessingJob> persisted =
                new AtomicReference<>();

        when(repository.findBySourceContentIdAndCandidateKeyAndJobType(
                85L,
                "candidate-key",
                MediaProcessingJobType.CREATIVE_RENDER
        )).thenAnswer(invocation -> Optional.ofNullable(persisted.get()));

        when(repository.saveAndFlush(any(MediaProcessingJob.class)))
                .thenAnswer(invocation -> {
                    MediaProcessingJob job = invocation.getArgument(0);
                    job.setId(501L);
                    persisted.set(job);
                    return job;
                });

        MediaProcessingJobService service =
                new MediaProcessingJobService(
                        repository,
                        productionRepository,
                        sourceContentRepository,
                        new MediaRetryProperties(3, 10),
                        new ObjectMapper()
                );

        CreativeRenderRequest request = request("candidate-0.mp4");

        MediaProcessingJob first =
                service.enqueueCreative(
                        85L,
                        "candidate-key",
                        0,
                        request
                );

        MediaProcessingJob second =
                service.enqueueCreative(
                        85L,
                        "candidate-key",
                        0,
                        request
                );

        assertThat(second).isSameAs(first);
        assertThat(first.getJobType())
                .isEqualTo(MediaProcessingJobType.CREATIVE_RENDER);
        assertThat(first.getSourceContentId()).isEqualTo(85L);
        assertThat(first.getCandidateIndex()).isZero();
        assertThat(first.getProductionJob()).isNull();
        assertThat(first.getScriptId()).isNull();
        assertThat(first.getCreativeRenderRequestJson())
                .contains("candidate-0.mp4");

        CreativeRenderRequest restored =
                service.deserializeCreativeRenderRequest(first);

        assertThat(restored.outputName())
                .isEqualTo("candidate-0.mp4");
        assertThat(restored.scenes()).hasSize(1);
    }


    @Test
    void pauseStopsCreativeRetryAndExplicitResumeQueuesImmediately() {
        MediaProcessingJobRepository repository = mock(MediaProcessingJobRepository.class);
        ContentProductionJobRepository productionRepository = mock(ContentProductionJobRepository.class);
        SourceContentRepository sourceContentRepository = mock(SourceContentRepository.class);

        MediaProcessingJob job = new MediaProcessingJob();
        job.setId(12L);
        job.setJobType(MediaProcessingJobType.CREATIVE_RENDER);
        job.setSourceContentId(86L);
        job.setStatus(MediaProcessingJobStatus.QUEUED);
        job.setRetryCount(2);
        job.setNextAttemptAt(java.time.Instant.now().plusSeconds(600));

        when(repository.findBySourceContentIdAndJobTypeOrderByCandidateIndexAsc(
                86L, MediaProcessingJobType.CREATIVE_RENDER
        )).thenReturn(List.of(job));
        when(repository.findById(12L)).thenReturn(Optional.of(job));

        MediaProcessingJobService service = new MediaProcessingJobService(
                repository,
                productionRepository,
                sourceContentRepository,
                new MediaRetryProperties(3, 10),
                new ObjectMapper()
        );

        service.pauseCreativeJobsForSource(86L);
        assertThat(job.getStatus()).isEqualTo(MediaProcessingJobStatus.PAUSED);
        assertThat(job.getNextAttemptAt()).isNull();

        MediaProcessingFailureResult failure = service.handleFailure(12L, "worker unavailable");
        assertThat(failure.retryScheduled()).isFalse();
        assertThat(job.getStatus()).isEqualTo(MediaProcessingJobStatus.PAUSED);
        assertThat(job.getNextAttemptAt()).isNull();

        service.resumeCreativeJobsForSource(86L);
        assertThat(job.getStatus()).isEqualTo(MediaProcessingJobStatus.QUEUED);
        assertThat(job.getNextAttemptAt()).isNull();
        assertThat(job.getRetryCount()).isEqualTo(2);
    }


    @Test
    void deterministicCreativeFailureSkipsAutomaticRetry() {
        MediaProcessingJobRepository repository = mock(MediaProcessingJobRepository.class);
        ContentProductionJobRepository productionRepository = mock(ContentProductionJobRepository.class);
        SourceContentRepository sourceContentRepository = mock(SourceContentRepository.class);

        MediaProcessingJob job = new MediaProcessingJob();
        job.setId(13L);
        job.setJobType(MediaProcessingJobType.CREATIVE_RENDER);
        job.setSourceContentId(86L);
        job.setStatus(MediaProcessingJobStatus.PROCESSING);
        job.setRetryCount(0);

        when(repository.findById(13L)).thenReturn(Optional.of(job));

        MediaProcessingJobService service = new MediaProcessingJobService(
                repository,
                productionRepository,
                sourceContentRepository,
                new MediaRetryProperties(3, 10),
                new ObjectMapper()
        );

        MediaProcessingFailureResult failure =
                service.handleFailure(13L, "HTTP 400 invalid render request", false);

        assertThat(failure.retryScheduled()).isFalse();
        assertThat(job.getStatus()).isEqualTo(MediaProcessingJobStatus.FAILED);
        assertThat(job.getNextAttemptAt()).isNull();
        assertThat(job.getRetryCount()).isZero();
    }


    @Test
    void resumesOneHealthyPausedCreativeJobWithoutTouchingRetryBudget() {
        MediaProcessingJobRepository repository = mock(MediaProcessingJobRepository.class);
        ContentProductionJobRepository productionRepository = mock(ContentProductionJobRepository.class);
        SourceContentRepository sourceContentRepository = mock(SourceContentRepository.class);

        MediaProcessingJob job = new MediaProcessingJob();
        job.setId(14L);
        job.setJobType(MediaProcessingJobType.CREATIVE_RENDER);
        job.setSourceContentId(86L);
        job.setStatus(MediaProcessingJobStatus.PAUSED);
        job.setRetryCount(1);

        when(repository.findById(14L)).thenReturn(Optional.of(job));
        when(repository.saveAndFlush(job)).thenReturn(job);

        MediaProcessingJobService service = new MediaProcessingJobService(
                repository,
                productionRepository,
                sourceContentRepository,
                new MediaRetryProperties(3, 10),
                new ObjectMapper()
        );

        MediaProcessingJob resumed = service.resumeCreativeJobIfPaused(14L);

        assertThat(resumed.getStatus()).isEqualTo(MediaProcessingJobStatus.QUEUED);
        assertThat(resumed.getRetryCount()).isEqualTo(1);
        assertThat(resumed.getNextAttemptAt()).isNull();
    }

    private CreativeRenderRequest request(String outputName) {
        CreativeScene scene = new CreativeScene(
                0,
                "PLAY_SOURCE",
                5,
                List.of(1L),
                1L,
                "NONE",
                null,
                null,
                false,
                "NORMAL"
        ).withResolvedSourceTiming(10.0, 15.0, null);

        return new CreativeRenderRequest(
                "local-media:///episode.mkv",
                List.of(scene),
                outputName,
                "FIT_BLUR",
                "SCENE",
                "24000/1001",
                1.0
        );
    }
}
