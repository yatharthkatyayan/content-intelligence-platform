package com.yatharth.contentplatform.content.video.media;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.content.moment.creative.CreativeScene;
import com.yatharth.contentplatform.content.moment.render.CreativeRenderRequest;
import com.yatharth.contentplatform.content.pipeline.ContentProductionJobRepository;
import com.yatharth.contentplatform.content.video.media.notification.MediaJobNotificationOutboxService;
import com.yatharth.contentplatform.content.video.media.artifact.RenderedShortArtifactService;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import org.junit.jupiter.api.Test;

import java.util.List;
import java.util.Optional;
import java.util.concurrent.atomic.AtomicReference;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.*;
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

        when(repository.findBySourceContentIdAndCandidateKeyAndRenderRevisionAndJobType(
                eq(85L),
                eq("candidate-key"),
                anyString(),
                eq(MediaProcessingJobType.CREATIVE_RENDER)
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
                        new ObjectMapper(),
                        mock(MediaJobNotificationOutboxService.class),
                        mock(RenderedShortArtifactService.class)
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
        assertThat(first.getRenderRevision()).hasSize(64);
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
    void creativeEnqueueCreatesNewJobForDifferentRenderRevision() {
        MediaProcessingJobRepository repository = mock(MediaProcessingJobRepository.class);
        ContentProductionJobRepository productionRepository =
                mock(ContentProductionJobRepository.class);
        SourceContentRepository sourceContentRepository =
                mock(SourceContentRepository.class);

        when(sourceContentRepository.findByIdForUpdate(85L))
                .thenReturn(Optional.of(new SourceContent()));

        java.util.Map<String, MediaProcessingJob> persistedByRevision =
                new java.util.HashMap<>();
        java.util.concurrent.atomic.AtomicLong ids =
                new java.util.concurrent.atomic.AtomicLong(600L);

        when(repository.findBySourceContentIdAndCandidateKeyAndRenderRevisionAndJobType(
                eq(85L),
                eq("candidate-key"),
                anyString(),
                eq(MediaProcessingJobType.CREATIVE_RENDER)
        )).thenAnswer(invocation ->
                Optional.ofNullable(
                        persistedByRevision.get(invocation.getArgument(2))
                )
        );

        when(repository.saveAndFlush(any(MediaProcessingJob.class)))
                .thenAnswer(invocation -> {
                    MediaProcessingJob job = invocation.getArgument(0);
                    job.setId(ids.getAndIncrement());
                    persistedByRevision.put(job.getRenderRevision(), job);
                    return job;
                });

        MediaProcessingJobService service = new MediaProcessingJobService(
                repository,
                productionRepository,
                sourceContentRepository,
                new MediaRetryProperties(3, 10),
                new ObjectMapper(),
                mock(MediaJobNotificationOutboxService.class),
                mock(RenderedShortArtifactService.class)
        );

        CreativeRenderRequest firstRequest = request("first.mp4");

        CreativeScene changedScene = new CreativeScene(
                0,
                "PLAY_SOURCE",
                6,
                List.of(1L),
                1L,
                "NONE",
                null,
                null,
                false,
                "NORMAL"
        ).withResolvedSourceTiming(10.0, 16.0, null);
        CreativeRenderRequest changedRequest = new CreativeRenderRequest(
                "local-media:///episode.mkv",
                List.of(changedScene),
                "second.mp4",
                "FIT_BLUR",
                "SCENE",
                "24000/1001",
                1.0
        );

        MediaProcessingJob first = service.enqueueCreative(
                85L, "candidate-key", 0, firstRequest
        );
        MediaProcessingJob sameRevision = service.enqueueCreative(
                85L, "candidate-key", 0, request("renamed.mp4")
        );
        MediaProcessingJob changedRevision = service.enqueueCreative(
                85L, "candidate-key", 0, changedRequest
        );

        assertThat(sameRevision).isSameAs(first);
        assertThat(changedRevision.getId()).isNotEqualTo(first.getId());
        assertThat(changedRevision.getRenderRevision())
                .isNotEqualTo(first.getRenderRevision());
    }

    @Test
    void creativeRenderRevisionIgnoresOutputNameButChangesWithExecutableContent() {
        MediaProcessingJobService service = new MediaProcessingJobService(
                mock(MediaProcessingJobRepository.class),
                mock(ContentProductionJobRepository.class),
                mock(SourceContentRepository.class),
                new MediaRetryProperties(3, 10),
                new ObjectMapper(),
                mock(MediaJobNotificationOutboxService.class),
                mock(RenderedShortArtifactService.class)
        );

        CreativeRenderRequest first = request("first-name.mp4");
        CreativeRenderRequest renamed = request("different-name.mp4");

        CreativeScene changedScene = new CreativeScene(
                0,
                "PLAY_SOURCE",
                6,
                List.of(1L),
                1L,
                "NONE",
                null,
                null,
                false,
                "NORMAL"
        ).withResolvedSourceTiming(10.0, 16.0, null);

        CreativeRenderRequest changed = new CreativeRenderRequest(
                "local-media:///episode.mkv",
                List.of(changedScene),
                "first-name.mp4",
                "FIT_BLUR",
                "SCENE",
                "24000/1001",
                1.0
        );

        assertThat(service.creativeRenderRevision(first))
                .isEqualTo(service.creativeRenderRevision(renamed));
        assertThat(service.creativeRenderRevision(first))
                .isNotEqualTo(service.creativeRenderRevision(changed));
    }

    @Test
    void originalDubVisualInsertChangesPersistedRenderRevisionAndRoundTrips() throws Exception {
        MediaProcessingJobService service = new MediaProcessingJobService(
                mock(MediaProcessingJobRepository.class),
                mock(ContentProductionJobRepository.class),
                mock(SourceContentRepository.class),
                new MediaRetryProperties(3, 10),
                new ObjectMapper(),
                mock(MediaJobNotificationOutboxService.class),
                mock(RenderedShortArtifactService.class)
        );
        CreativeRenderRequest original = request("same.mp4");
        assertThat(new ObjectMapper().writeValueAsString(original))
                .doesNotContain("videoReactionInserts");
        var insert = new com.yatharth.contentplatform.content.moment.render.SourceVideoReactionInsert(
                0, 12.0, 14.0, 9.0, "PORTRAIT_CENTER");
        CreativeRenderRequest reaction = new CreativeRenderRequest(
                original.sourceUrl(), original.scenes(), "same.mp4",
                original.imageFramingPolicy(), original.videoFramingPolicy(),
                original.outputFrameRate(), original.narrationPlaybackRate(),
                original.sourceDialogueWords(), original.videoShotEdits(),
                List.of(insert));
        assertThat(service.creativeRenderRevision(original))
                .isNotEqualTo(service.creativeRenderRevision(reaction));
        var objectMapper = new ObjectMapper();
        CreativeRenderRequest roundTrip = objectMapper.readValue(
                objectMapper.writeValueAsString(reaction),
                CreativeRenderRequest.class);
        assertThat(roundTrip.videoReactionInserts())
                .containsExactly(insert);
    }

    @Test
    void explicitApprovedG9GradeSurvivesJsonAndChangesOnlyNewAnimeRevision() throws Exception {
        var service = new MediaProcessingJobService(
                mock(MediaProcessingJobRepository.class),
                mock(ContentProductionJobRepository.class),
                mock(SourceContentRepository.class),
                new MediaRetryProperties(3, 10),
                new ObjectMapper(),
                mock(MediaJobNotificationOutboxService.class),
                mock(RenderedShortArtifactService.class));
        var legacy = request("legacy.mp4");
        var graded = new CreativeRenderRequest(
                legacy.sourceUrl(), legacy.scenes(), "graded.mp4",
                legacy.imageFramingPolicy(), legacy.videoFramingPolicy(),
                legacy.outputFrameRate(), legacy.narrationPlaybackRate(),
                legacy.sourceDialogueWords(), legacy.videoShotEdits(),
                legacy.videoReactionInserts(), "PREMIUM_SDR_MAX_RICH", "STANDARD_1080");
        assertThat(new ObjectMapper().writeValueAsString(legacy))
                .doesNotContain("pictureGrade", "renderProfile");
        String json = new ObjectMapper().writeValueAsString(graded);
        assertThat(json).contains("pictureGrade", "PREMIUM_SDR_MAX_RICH");
        assertThat(json).contains("renderProfile", "STANDARD_1080");
        var roundTrip = new ObjectMapper().readValue(json, CreativeRenderRequest.class);
        assertThat(roundTrip.pictureGrade()).isEqualTo("PREMIUM_SDR_MAX_RICH");
        assertThat(roundTrip.renderProfile()).isEqualTo("STANDARD_1080");
        assertThat(service.creativeRenderRevision(legacy))
                .isNotEqualTo(service.creativeRenderRevision(graded));
    }

    @Test
    void currentCreativeJobsKeepOnlyLatestRevisionPerCandidate() {
        MediaProcessingJobRepository repository = mock(MediaProcessingJobRepository.class);
        MediaProcessingJobService service = new MediaProcessingJobService(
                repository,
                mock(ContentProductionJobRepository.class),
                mock(SourceContentRepository.class),
                new MediaRetryProperties(3, 10),
                new ObjectMapper(),
                mock(MediaJobNotificationOutboxService.class),
                mock(RenderedShortArtifactService.class)
        );

        MediaProcessingJob oldJob = creativeJob(19L, "candidate-a", 5,
                java.time.Instant.parse("2026-09-30T18:00:00Z"),
                MediaProcessingJobStatus.COMPLETED);
        MediaProcessingJob newJob = creativeJob(20L, "candidate-a", 5,
                java.time.Instant.parse("2026-09-30T19:00:00Z"),
                MediaProcessingJobStatus.QUEUED);
        MediaProcessingJob otherCandidate = creativeJob(21L, "candidate-b", 1,
                java.time.Instant.parse("2026-09-30T18:30:00Z"),
                MediaProcessingJobStatus.COMPLETED);

        when(repository.findBySourceContentIdAndJobTypeOrderByCandidateIndexAsc(
                86L, MediaProcessingJobType.CREATIVE_RENDER
        )).thenReturn(List.of(otherCandidate, oldJob, newJob));

        assertThat(service.findCurrentCreativeJobsForSource(86L))
                .extracting(MediaProcessingJob::getId)
                .containsExactly(21L, 20L);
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
        job.setCandidateKey("candidate-a");
        job.setCandidateIndex(0);
        job.setCreatedAt(java.time.Instant.parse("2026-09-30T18:00:00Z"));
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
                new ObjectMapper(),
                mock(MediaJobNotificationOutboxService.class),
                mock(RenderedShortArtifactService.class)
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
                new ObjectMapper(),
                mock(MediaJobNotificationOutboxService.class),
                mock(RenderedShortArtifactService.class)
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
                new ObjectMapper(),
                mock(MediaJobNotificationOutboxService.class),
                mock(RenderedShortArtifactService.class)
        );

        MediaProcessingJob resumed = service.resumeCreativeJobIfPaused(14L);

        assertThat(resumed.getStatus()).isEqualTo(MediaProcessingJobStatus.QUEUED);
        assertThat(resumed.getRetryCount()).isEqualTo(1);
        assertThat(resumed.getNextAttemptAt()).isNull();
    }

    @Test
    void completedRenderMustNotRetryWhenArtifactRegistrationFails() {
        MediaProcessingJobRepository repository = mock(MediaProcessingJobRepository.class);
        RenderedShortArtifactService artifactService = mock(RenderedShortArtifactService.class);
        MediaProcessingJob job = new MediaProcessingJob();
        job.setId(37L);
        job.setJobType(MediaProcessingJobType.CREATIVE_RENDER);
        job.setStatus(MediaProcessingJobStatus.PROCESSING);
        job.setRetryCount(2);
        when(repository.findById(37L)).thenReturn(Optional.of(job));
        when(repository.save(job)).thenReturn(job);
        org.mockito.Mockito.doThrow(new IllegalStateException("R2 artifact registration failed"))
                .when(artifactService).queueForCommittedJob(job);

        MediaProcessingJobService service = new MediaProcessingJobService(
                repository, mock(ContentProductionJobRepository.class),
                mock(SourceContentRepository.class), new MediaRetryProperties(3, 10),
                new ObjectMapper(), mock(MediaJobNotificationOutboxService.class),
                artifactService
        );

        service.complete(37L, "generated/videos/source95.mp4", 92);

        assertThat(job.getStatus()).isEqualTo(MediaProcessingJobStatus.COMPLETED);
        assertThat(job.getOutputFilePath()).isEqualTo("generated/videos/source95.mp4");
        assertThat(job.getDurationSeconds()).isEqualTo(92);
        assertThat(job.getCompletedAt()).isNotNull();
        verify(artifactService).queueForCommittedJob(job);
    }

    private MediaProcessingJob creativeJob(
            Long id,
            String candidateKey,
            int candidateIndex,
            java.time.Instant createdAt,
            MediaProcessingJobStatus status
    ) {
        MediaProcessingJob job = new MediaProcessingJob();
        job.setId(id);
        job.setJobType(MediaProcessingJobType.CREATIVE_RENDER);
        job.setSourceContentId(86L);
        job.setCandidateKey(candidateKey);
        job.setCandidateIndex(candidateIndex);
        job.setCreatedAt(createdAt);
        job.setStatus(status);
        return job;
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
