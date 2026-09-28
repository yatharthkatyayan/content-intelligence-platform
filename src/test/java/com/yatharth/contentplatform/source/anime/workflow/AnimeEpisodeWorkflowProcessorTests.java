package com.yatharth.contentplatform.source.anime.workflow;

import com.yatharth.contentplatform.content.video.media.MediaProcessingJob;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobService;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobStatus;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptCacheService;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptSegmentMaterializer;
import com.yatharth.contentplatform.source.anime.video.AnimeEpisodeVideoAnalysisService;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import org.junit.jupiter.api.Test;

import java.util.List;

import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

class AnimeEpisodeWorkflowProcessorTests {

    @Test
    void completesWorkflowAfterAllCandidateMediaJobsComplete() {
        AnimeEpisodeWorkflowService workflowService =
                mock(AnimeEpisodeWorkflowService.class);
        MediaProcessingJobService mediaJobService =
                mock(MediaProcessingJobService.class);

        AnimeEpisodeWorkflow workflow = workflow(
                AnimeEpisodeWorkflowStage.MEDIA_RENDERING,
                3
        );
        when(workflowService.claimNext("anime-episode-workflow-1"))
                .thenReturn(workflow);

        when(mediaJobService.findCreativeJobsForSource(85L))
                .thenReturn(List.of(
                        mediaJob(MediaProcessingJobStatus.COMPLETED),
                        mediaJob(MediaProcessingJobStatus.COMPLETED),
                        mediaJob(MediaProcessingJobStatus.COMPLETED)
                ));

        processor(workflowService, mediaJobService).processNext();

        verify(workflowService).complete(7L, false);
    }

    @Test
    void reportsCompletedWithFailuresAfterMediaRetriesAreExhausted() {
        AnimeEpisodeWorkflowService workflowService =
                mock(AnimeEpisodeWorkflowService.class);
        MediaProcessingJobService mediaJobService =
                mock(MediaProcessingJobService.class);

        AnimeEpisodeWorkflow workflow = workflow(
                AnimeEpisodeWorkflowStage.MEDIA_RENDERING,
                2
        );
        when(workflowService.claimNext("anime-episode-workflow-1"))
                .thenReturn(workflow);

        when(mediaJobService.findCreativeJobsForSource(85L))
                .thenReturn(List.of(
                        mediaJob(MediaProcessingJobStatus.COMPLETED),
                        mediaJob(MediaProcessingJobStatus.FAILED)
                ));

        processor(workflowService, mediaJobService).processNext();

        verify(workflowService).complete(7L, true);
    }

    private AnimeEpisodeWorkflowProcessor processor(
            AnimeEpisodeWorkflowService workflowService,
            MediaProcessingJobService mediaJobService
    ) {
        return new AnimeEpisodeWorkflowProcessor(
                workflowService,
                new AnimeEpisodeWorkflowProperties(
                        8,
                        30,
                        900,
                        5,
                        60.0,
                        6.0,
                        60
                ),
                mock(SourceContentRepository.class),
                mock(AnimeDubTranscriptCacheService.class),
                mock(AnimeDubTranscriptSegmentMaterializer.class),
                mock(AnimeEpisodeVideoAnalysisService.class),
                null,
                null,
                mediaJobService
        );
    }

    private AnimeEpisodeWorkflow workflow(
            AnimeEpisodeWorkflowStage stage,
            int candidateCount
    ) {
        SourceContent sourceContent = new SourceContent();
        sourceContent.setId(85L);

        AnimeEpisodeWorkflow workflow = new AnimeEpisodeWorkflow();
        workflow.setId(7L);
        workflow.setSourceContent(sourceContent);
        workflow.setStage(stage);
        workflow.setStatus(AnimeEpisodeWorkflowStatus.PROCESSING);
        workflow.setRetryCount(0);
        workflow.setDiscoveredCandidateCount(candidateCount);
        return workflow;
    }

    private MediaProcessingJob mediaJob(MediaProcessingJobStatus status) {
        MediaProcessingJob job = new MediaProcessingJob();
        job.setStatus(status);
        return job;
    }
}
