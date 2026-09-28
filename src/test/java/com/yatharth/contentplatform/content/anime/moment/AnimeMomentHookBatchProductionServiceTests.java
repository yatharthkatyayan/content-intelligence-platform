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

        when(pipelineService.discoverCandidates(85L))
                .thenReturn(List.of(first, second));
        when(pipelineService.createPlanForCandidate(85L, first))
                .thenReturn(plan(first));
        when(pipelineService.createPlanForCandidate(85L, second))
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

        when(pipelineService.discoverCandidates(85L))
                .thenReturn(List.of(first, second));
        when(pipelineService.createPlanForCandidate(85L, first))
                .thenThrow(new IllegalStateException("bad plan"));
        when(pipelineService.createPlanForCandidate(85L, second))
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
        when(pipelineService.discoverCandidates(85L))
                .thenReturn(List.of(candidate));
        when(pipelineService.createPlanForCandidate(85L, candidate))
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

        when(pipelineService.discoverCandidates(85L))
                .thenReturn(List.of(candidate));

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
        verify(pipelineService, never()).createPlanForCandidate(anyLong(), any());
        verify(mediaJobService, never()).enqueueCreative(
                anyLong(), anyString(), anyInt(), any()
        );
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
