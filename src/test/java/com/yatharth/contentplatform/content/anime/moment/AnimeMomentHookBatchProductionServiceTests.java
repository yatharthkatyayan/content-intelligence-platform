package com.yatharth.contentplatform.content.anime.moment;

import com.yatharth.contentplatform.ai.AiTransientException;
import com.yatharth.contentplatform.content.moment.CandidateMoment;
import com.yatharth.contentplatform.content.moment.creative.CreativeScene;
import com.yatharth.contentplatform.content.moment.render.CreativeRenderRequest;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJob;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobService;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobStatus;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentCaptor;

import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;

class AnimeMomentHookBatchProductionServiceTests {

    @Test
    void queuesEveryDiscoveredCandidateWithIndependentCreativeJob() {
        AnimeMomentHookPipelineService pipelineService =
                mock(AnimeMomentHookPipelineService.class);
        MediaProcessingJobService mediaJobService =
                mock(MediaProcessingJobService.class);

        CandidateMoment first = candidate(10L, 11L, 95);
        CandidateMoment second = candidate(20L, 21L, 88);

        AnimeMomentHookCandidateDefinition firstDefinition = definition(0, first);
        AnimeMomentHookCandidateDefinition secondDefinition = definition(1, second);

        when(pipelineService.discoverCandidateDefinitions(85L))
                .thenReturn(List.of(firstDefinition, secondDefinition));
        when(pipelineService.createPlanForCandidateDefinition(85L, firstDefinition))
                .thenReturn(plan(first));
        when(pipelineService.createPlanForCandidateDefinition(85L, secondDefinition))
                .thenReturn(plan(second));

        when(mediaJobService.enqueueCreative(
                eq(85L),
                anyString(),
                anyInt(),
                any(CreativeRenderRequest.class)
        )).thenAnswer(invocation -> {
            MediaProcessingJob job = new MediaProcessingJob();
            Integer index = invocation.getArgument(2);
            job.setId(700L + index);
            job.setStatus(MediaProcessingJobStatus.QUEUED);
            return job;
        });

        AnimeMomentHookBatchProductionService service =
                new AnimeMomentHookBatchProductionService(
                        pipelineService,
                        mediaJobService
                );

        AnimeMomentHookBatchQueueResponse response =
                service.queueAllCandidates(85L);

        assertThat(response.discoveredCandidateCount()).isEqualTo(2);
        assertThat(response.queuedOrExistingCount()).isEqualTo(2);
        assertThat(response.planningFailedCount()).isZero();
        assertThat(response.candidates())
                .extracting(AnimeMomentHookCandidateQueueResult::mediaJobId)
                .containsExactly(700L, 701L);

        ArgumentCaptor<CreativeRenderRequest> requestCaptor =
                ArgumentCaptor.forClass(CreativeRenderRequest.class);

        verify(mediaJobService, times(2)).enqueueCreative(
                eq(85L),
                anyString(),
                anyInt(),
                requestCaptor.capture()
        );

        assertThat(requestCaptor.getAllValues())
                .extracting(CreativeRenderRequest::outputName)
                .allSatisfy(name ->
                        assertThat(name)
                                .startsWith("content-85-moment-hook-candidate-")
                                .endsWith(".mp4")
                );
    }

    @Test
    void planningFailureDoesNotBlockLaterCandidates() {
        AnimeMomentHookPipelineService pipelineService =
                mock(AnimeMomentHookPipelineService.class);
        MediaProcessingJobService mediaJobService =
                mock(MediaProcessingJobService.class);

        CandidateMoment first = candidate(10L, 11L, 95);
        CandidateMoment second = candidate(20L, 21L, 88);

        AnimeMomentHookCandidateDefinition firstDefinition = definition(0, first);
        AnimeMomentHookCandidateDefinition secondDefinition = definition(1, second);

        when(pipelineService.discoverCandidateDefinitions(85L))
                .thenReturn(List.of(firstDefinition, secondDefinition));
        when(pipelineService.createPlanForCandidateDefinition(85L, firstDefinition))
                .thenThrow(new IllegalStateException("bad plan"));
        when(pipelineService.createPlanForCandidateDefinition(85L, secondDefinition))
                .thenReturn(plan(second));

        MediaProcessingJob secondJob = new MediaProcessingJob();
        secondJob.setId(701L);
        secondJob.setStatus(MediaProcessingJobStatus.QUEUED);

        when(mediaJobService.enqueueCreative(
                eq(85L), anyString(), eq(1), any(CreativeRenderRequest.class)
        )).thenReturn(secondJob);

        AnimeMomentHookBatchProductionService service =
                new AnimeMomentHookBatchProductionService(
                        pipelineService,
                        mediaJobService
                );

        AnimeMomentHookBatchQueueResponse response =
                service.queueAllCandidates(85L);

        assertThat(response.planningFailedCount()).isEqualTo(1);
        assertThat(response.queuedOrExistingCount()).isEqualTo(1);
        assertThat(response.candidates().get(0).planningError())
                .contains("bad plan");
        assertThat(response.candidates().get(1).mediaJobId())
                .isEqualTo(701L);
    }




    @Test
    void marksTransientGeminiPlanningFailureAsRetryable() {
        AnimeMomentHookPipelineService pipelineService =
                mock(AnimeMomentHookPipelineService.class);
        MediaProcessingJobService mediaJobService =
                mock(MediaProcessingJobService.class);

        CandidateMoment candidate = candidate(10L, 11L, 95);
        AnimeMomentHookCandidateDefinition definition = definition(0, candidate);

        when(pipelineService.discoverCandidateDefinitions(85L))
                .thenReturn(List.of(definition));
        when(pipelineService.createPlanForCandidateDefinition(85L, definition))
                .thenThrow(new AiTransientException("Gemini 503"));

        AnimeMomentHookBatchProductionService service =
                new AnimeMomentHookBatchProductionService(
                        pipelineService,
                        mediaJobService
                );

        AnimeMomentHookBatchQueueResponse response =
                service.queueAllCandidates(85L);

        assertThat(response.planningFailedCount()).isEqualTo(1);
        assertThat(response.candidates().get(0).retryablePlanningError())
                .isTrue();
    }

    @Test
    void candidateKeyIsStableForSameSegmentSet() {
        AnimeMomentHookBatchProductionService service =
                new AnimeMomentHookBatchProductionService(null, null);

        CandidateMoment first = new CandidateMoment(
                List.of(10L, 11L, 12L),
                "a",
                "a",
                95
        );
        CandidateMoment reordered = new CandidateMoment(
                List.of(12L, 10L, 11L),
                "different wording",
                "different angle",
                50
        );

        assertThat(service.candidateKey(85L, first))
                .isEqualTo(service.candidateKey(85L, reordered));
    }

    @Test
    void existingCreativeJobSkipsExpensiveReplanning() {
        AnimeMomentHookPipelineService pipelineService =
                mock(AnimeMomentHookPipelineService.class);
        MediaProcessingJobService mediaJobService =
                mock(MediaProcessingJobService.class);

        CandidateMoment candidate = candidate(10L, 11L, 95);

        AnimeMomentHookCandidateDefinition definition = definition(0, candidate);

        when(pipelineService.discoverCandidateDefinitions(85L))
                .thenReturn(List.of(definition));

        AnimeMomentHookBatchProductionService service =
                new AnimeMomentHookBatchProductionService(
                        pipelineService,
                        mediaJobService
                );

        String candidateKey = service.candidateKey(85L, candidate);

        MediaProcessingJob existing = new MediaProcessingJob();
        existing.setId(900L);
        existing.setStatus(MediaProcessingJobStatus.COMPLETED);

        when(mediaJobService.findCreativeJobForCandidate(85L, candidateKey))
                .thenReturn(existing);

        AnimeMomentHookBatchQueueResponse response =
                service.queueAllCandidates(85L);

        assertThat(response.queuedOrExistingCount()).isEqualTo(1);
        assertThat(response.candidates().get(0).mediaJobId()).isEqualTo(900L);
        verify(pipelineService, never()).createPlanForCandidateDefinition(anyLong(), any());
        verify(mediaJobService, never()).enqueueCreative(
                anyLong(), anyString(), anyInt(), any()
        );
    }


    @Test
    void repeatedExternalEditorialQueueUsesSameCandidateKeyAndDoesNotDuplicateJob() {
        AnimeMomentHookPipelineService pipelineService =
                mock(AnimeMomentHookPipelineService.class);
        MediaProcessingJobService mediaJobService =
                mock(MediaProcessingJobService.class);

        CandidateMoment candidate = candidate(10L, 11L, 50);
        AnimeMomentHookCandidateDefinition definition =
                externalDefinition(0, "stable-gpt-key", candidate);

        when(pipelineService.discoverCandidateDefinitions(86L))
                .thenReturn(List.of(definition));
        when(pipelineService.createPlanForCandidateDefinition(86L, definition))
                .thenReturn(plan(candidate));
        when(mediaJobService.creativeRenderRevision(any(CreativeRenderRequest.class)))
                .thenReturn("revision-1");

        MediaProcessingJob queued = new MediaProcessingJob();
        queued.setId(950L);
        queued.setStatus(MediaProcessingJobStatus.QUEUED);
        queued.setCandidateIndex(0);

        when(mediaJobService.findCreativeJobForCandidateRevision(
                86L,
                "stable-gpt-key",
                "revision-1"
        )).thenReturn(null, queued);
        when(mediaJobService.enqueueCreative(
                eq(86L),
                eq("stable-gpt-key"),
                eq(0),
                eq("revision-1"),
                any(CreativeRenderRequest.class)
        )).thenReturn(queued);

        AnimeMomentHookBatchProductionService service =
                new AnimeMomentHookBatchProductionService(
                        pipelineService,
                        mediaJobService
                );

        AnimeMomentHookBatchQueueResponse first =
                service.queueAllCandidates(86L);
        AnimeMomentHookBatchQueueResponse second =
                service.queueAllCandidates(86L);

        assertThat(first.candidates().getFirst().candidateKey())
                .isEqualTo("stable-gpt-key");
        assertThat(second.candidates().getFirst().candidateKey())
                .isEqualTo("stable-gpt-key");
        assertThat(second.candidates().getFirst().mediaJobId())
                .isEqualTo(950L);

        verify(mediaJobService, times(1)).enqueueCreative(
                eq(86L),
                eq("stable-gpt-key"),
                eq(0),
                eq("revision-1"),
                any(CreativeRenderRequest.class)
        );
        verify(pipelineService, times(2))
                .createPlanForCandidateDefinition(86L, definition);
    }

    @Test
    void queuesSingleExternalCandidateByStableKeyAndPreservesSourceOrder() {
        AnimeMomentHookPipelineService pipelineService =
                mock(AnimeMomentHookPipelineService.class);
        MediaProcessingJobService mediaJobService =
                mock(MediaProcessingJobService.class);

        CandidateMoment first = candidate(10L, 11L, 50);
        CandidateMoment highest = candidate(30L, 31L, 98);

        AnimeMomentHookCandidateDefinition firstDefinition =
                externalDefinition(0, "candidate-first", first);
        AnimeMomentHookCandidateDefinition highestDefinition =
                externalDefinition(5, "strongest-to-fushiguro-cliffhanger", highest);

        when(pipelineService.discoverCandidateDefinitions(86L))
                .thenReturn(List.of(firstDefinition, highestDefinition));
        when(pipelineService.createPlanForCandidateDefinition(86L, highestDefinition))
                .thenReturn(plan(highest));
        when(mediaJobService.creativeRenderRevision(any(CreativeRenderRequest.class)))
                .thenReturn("revision-5");

        MediaProcessingJob queued = new MediaProcessingJob();
        queued.setId(980L);
        queued.setStatus(MediaProcessingJobStatus.QUEUED);
        queued.setCandidateIndex(5);

        when(mediaJobService.enqueueCreative(
                eq(86L),
                eq("strongest-to-fushiguro-cliffhanger"),
                eq(5),
                eq("revision-5"),
                any(CreativeRenderRequest.class)
        )).thenReturn(queued);

        AnimeMomentHookBatchProductionService service =
                new AnimeMomentHookBatchProductionService(
                        pipelineService,
                        mediaJobService
                );

        AnimeMomentHookCandidateQueueResult result =
                service.queueCandidateByKey(
                        86L,
                        "strongest-to-fushiguro-cliffhanger"
                );

        assertThat(result.candidateKey())
                .isEqualTo("strongest-to-fushiguro-cliffhanger");
        assertThat(result.candidateIndex()).isEqualTo(5);
        assertThat(result.mediaJobId()).isEqualTo(980L);
        assertThat(result.outputName())
                .startsWith("content-86-moment-hook-candidate-5-");

        verify(pipelineService).createPlanForCandidateDefinition(
                86L,
                highestDefinition
        );
        verify(pipelineService, never()).createPlanForCandidateDefinition(
                86L,
                firstDefinition
        );
        verify(mediaJobService).enqueueCreative(
                eq(86L),
                eq("strongest-to-fushiguro-cliffhanger"),
                eq(5),
                eq("revision-5"),
                any(CreativeRenderRequest.class)
        );
    }

    @Test
    void changedExternalRenderRevisionCreatesNewJobInsteadOfReusingCompletedHistory() {
        AnimeMomentHookPipelineService pipelineService =
                mock(AnimeMomentHookPipelineService.class);
        MediaProcessingJobService mediaJobService =
                mock(MediaProcessingJobService.class);

        CandidateMoment candidate = candidate(30L, 31L, 98);
        AnimeMomentHookCandidateDefinition definition =
                externalDefinition(5, "strongest-to-fushiguro-cliffhanger", candidate);

        when(pipelineService.discoverCandidateDefinitions(86L))
                .thenReturn(List.of(definition));
        when(pipelineService.createPlanForCandidateDefinition(86L, definition))
                .thenReturn(plan(candidate));
        when(mediaJobService.creativeRenderRevision(any(CreativeRenderRequest.class)))
                .thenReturn("new-revision");
        when(mediaJobService.findCreativeJobForCandidateRevision(
                86L,
                "strongest-to-fushiguro-cliffhanger",
                "new-revision"
        )).thenReturn(null);

        MediaProcessingJob queued = new MediaProcessingJob();
        queued.setId(981L);
        queued.setStatus(MediaProcessingJobStatus.QUEUED);
        queued.setCandidateIndex(5);
        queued.setRenderRevision("new-revision");

        when(mediaJobService.enqueueCreative(
                eq(86L),
                eq("strongest-to-fushiguro-cliffhanger"),
                eq(5),
                eq("new-revision"),
                any(CreativeRenderRequest.class)
        )).thenReturn(queued);

        AnimeMomentHookBatchProductionService service =
                new AnimeMomentHookBatchProductionService(
                        pipelineService,
                        mediaJobService
                );

        AnimeMomentHookBatchQueueResponse response = service.queueAllCandidates(86L);

        assertThat(response.candidates().getFirst().mediaJobId()).isEqualTo(981L);
        assertThat(response.candidates().getFirst().mediaStatus())
                .isEqualTo(MediaProcessingJobStatus.QUEUED);
        assertThat(response.candidates().getFirst().outputName())
                .contains("-rnew-revi.mp4");

        verify(mediaJobService, never()).findCreativeJobForCandidate(
                86L,
                "strongest-to-fushiguro-cliffhanger"
        );
        verify(mediaJobService).enqueueCreative(
                eq(86L),
                eq("strongest-to-fushiguro-cliffhanger"),
                eq(5),
                eq("new-revision"),
                any(CreativeRenderRequest.class)
        );
    }

    @Test
    void forceReplanReplacesCompletedSingleCandidateJobWithCurrentFinalPlan() {
        AnimeMomentHookPipelineService pipelineService =
                mock(AnimeMomentHookPipelineService.class);
        MediaProcessingJobService mediaJobService =
                mock(MediaProcessingJobService.class);

        CandidateMoment candidate = candidate(30L, 31L, 98);
        AnimeMomentHookCandidateDefinition definition =
                externalDefinition(5, "strongest-to-fushiguro-cliffhanger", candidate);

        when(pipelineService.discoverCandidateDefinitions(86L))
                .thenReturn(List.of(definition));
        when(pipelineService.createPlanForCandidateDefinition(86L, definition))
                .thenReturn(plan(candidate));
        when(mediaJobService.creativeRenderRevision(any(CreativeRenderRequest.class)))
                .thenReturn("revision-force");

        MediaProcessingJob completed = new MediaProcessingJob();
        completed.setId(980L);
        completed.setStatus(MediaProcessingJobStatus.COMPLETED);
        completed.setCandidateIndex(5);

        MediaProcessingJob requeued = new MediaProcessingJob();
        requeued.setId(980L);
        requeued.setStatus(MediaProcessingJobStatus.QUEUED);
        requeued.setCandidateIndex(5);

        when(mediaJobService.findCreativeJobForCandidateRevision(
                86L,
                "strongest-to-fushiguro-cliffhanger",
                "revision-force"
        )).thenReturn(completed);
        when(mediaJobService.replaceCreativeRequestAndRequeue(
                eq(980L),
                any(CreativeRenderRequest.class)
        )).thenReturn(requeued);

        AnimeMomentHookBatchProductionService service =
                new AnimeMomentHookBatchProductionService(
                        pipelineService,
                        mediaJobService
                );

        AnimeMomentHookCandidateQueueResult result = service.queueCandidateByKey(
                86L,
                "strongest-to-fushiguro-cliffhanger",
                true
        );

        assertThat(result.mediaJobId()).isEqualTo(980L);
        assertThat(result.mediaStatus()).isEqualTo(MediaProcessingJobStatus.QUEUED);
        verify(pipelineService).createPlanForCandidateDefinition(86L, definition);
        verify(mediaJobService).replaceCreativeRequestAndRequeue(
                eq(980L),
                any(CreativeRenderRequest.class)
        );
        verify(mediaJobService, never()).enqueueCreative(
                anyLong(), anyString(), anyInt(), any()
        );
    }

    @Test
    void externalEditorialCandidateUsesPersistedCandidateKeyAndPackageOrder() {
        AnimeMomentHookPipelineService pipelineService =
                mock(AnimeMomentHookPipelineService.class);
        MediaProcessingJobService mediaJobService =
                mock(MediaProcessingJobService.class);

        CandidateMoment first = candidate(30L, 31L, 10);
        CandidateMoment second = candidate(10L, 11L, 99);

        AnimeMomentHookCandidateDefinition firstDefinition =
                externalDefinition(0, "gpt-first", first);
        AnimeMomentHookCandidateDefinition secondDefinition =
                externalDefinition(1, "gpt-second", second);

        when(pipelineService.discoverCandidateDefinitions(86L))
                .thenReturn(List.of(firstDefinition, secondDefinition));
        when(pipelineService.createPlanForCandidateDefinition(86L, firstDefinition))
                .thenReturn(plan(first));
        when(pipelineService.createPlanForCandidateDefinition(86L, secondDefinition))
                .thenReturn(plan(second));
        when(mediaJobService.creativeRenderRevision(any(CreativeRenderRequest.class)))
                .thenReturn("revision-first", "revision-second");

        MediaProcessingJob firstExisting = new MediaProcessingJob();
        firstExisting.setId(901L);
        firstExisting.setStatus(MediaProcessingJobStatus.COMPLETED);
        firstExisting.setCandidateIndex(0);

        MediaProcessingJob secondExisting = new MediaProcessingJob();
        secondExisting.setId(902L);
        secondExisting.setStatus(MediaProcessingJobStatus.COMPLETED);
        secondExisting.setCandidateIndex(1);

        when(mediaJobService.findCreativeJobForCandidateRevision(
                86L, "gpt-first", "revision-first"
        )).thenReturn(firstExisting);
        when(mediaJobService.findCreativeJobForCandidateRevision(
                86L, "gpt-second", "revision-second"
        )).thenReturn(secondExisting);

        AnimeMomentHookBatchProductionService service =
                new AnimeMomentHookBatchProductionService(
                        pipelineService,
                        mediaJobService
                );

        AnimeMomentHookBatchQueueResponse response =
                service.queueAllCandidates(86L);

        assertThat(response.candidates())
                .extracting(AnimeMomentHookCandidateQueueResult::candidateKey)
                .containsExactly("gpt-first", "gpt-second");

        verify(mediaJobService).findCreativeJobForCandidateRevision(
                86L, "gpt-first", "revision-first"
        );
        verify(mediaJobService).findCreativeJobForCandidateRevision(
                86L, "gpt-second", "revision-second"
        );
        verify(pipelineService).createPlanForCandidateDefinition(86L, firstDefinition);
        verify(pipelineService).createPlanForCandidateDefinition(86L, secondDefinition);
    }

    private CandidateMoment candidate(
            long firstSegment,
            long secondSegment,
            int score
    ) {
        return new CandidateMoment(
                List.of(firstSegment, secondSegment),
                "candidate",
                "angle",
                score
        );
    }

    private AnimeMomentHookCandidateDefinition definition(
            int sourceOrder,
            CandidateMoment candidate
    ) {
        return AnimeMomentHookCandidateDefinition.legacy(
                sourceOrder,
                candidate
        );
    }

    private AnimeMomentHookCandidateDefinition externalDefinition(
            int sourceOrder,
            String candidateKey,
            CandidateMoment candidate
    ) {
        var editorial = new com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageSubmission.Candidate(
                candidateKey,
                "title",
                "hook",
                0.0,
                30.0,
                "story",
                "HYPE",
                "why",
                30,
                List.of(new com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageSubmission.Anchor(
                        "anchor",
                        "ACTION",
                        1.0,
                        5.0,
                        "action",
                        "REQUIRED",
                        true,
                        true
                )),
                List.of(),
                List.of("anchor")
        );

        return new AnimeMomentHookCandidateDefinition(
                sourceOrder,
                candidateKey,
                candidate,
                null,
                editorial,
                "source",
                "context",
                "gpt-5.6-sol"
        );
    }

    private AnimeMomentHookPlanResponse plan(
            CandidateMoment candidate
    ) {
        return new AnimeMomentHookPlanResponse(
                List.of(candidate),
                candidate,
                null,
                null,
                null,
                null,
                request()
        );
    }

    private CreativeRenderRequest request() {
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
                "old-name.mp4",
                "FIT_BLUR",
                "SCENE",
                "24000/1001",
                1.0
        );
    }
}
