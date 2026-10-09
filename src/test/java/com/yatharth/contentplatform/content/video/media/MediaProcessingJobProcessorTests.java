package com.yatharth.contentplatform.content.video.media;

import com.yatharth.contentplatform.content.moment.creative.CreativeScene;
import com.yatharth.contentplatform.content.moment.render.CreativeRenderRequest;
import com.yatharth.contentplatform.content.pipeline.ProductionJobLogService;
import com.yatharth.contentplatform.content.pipeline.ProductionJobTrackingService;
import com.yatharth.contentplatform.content.video.assembly.FfmpegVideoAssemblyEngine;
import com.yatharth.contentplatform.content.video.quality.VideoQualityService;
import com.yatharth.contentplatform.content.video.service.VideoService;
import com.yatharth.contentplatform.publication.service.PublicationService;
import org.junit.jupiter.api.Test;

import java.util.List;

import static org.mockito.Mockito.*;

class MediaProcessingJobProcessorTests {

    @Test
    void creativeJobUsesRenderCreativeAndCompletesWithoutLegacyAssembly() {
        MediaProcessingJobService jobService =
                mock(MediaProcessingJobService.class);
        MediaAssemblyDataService assemblyDataService =
                mock(MediaAssemblyDataService.class);
        FfmpegVideoAssemblyEngine assemblyEngine =
                mock(FfmpegVideoAssemblyEngine.class);
        MediaWorkerClient mediaWorkerClient =
                mock(MediaWorkerClient.class);
        VideoService videoService = mock(VideoService.class);
        VideoQualityService qualityService = mock(VideoQualityService.class);
        PublicationService publicationService = mock(PublicationService.class);
        ProductionJobTrackingService trackingService =
                mock(ProductionJobTrackingService.class);
        ProductionJobLogService logService =
                mock(ProductionJobLogService.class);

        MediaProcessingJob job = new MediaProcessingJob();
        job.setId(501L);
        job.setJobType(MediaProcessingJobType.CREATIVE_RENDER);
        job.setSourceContentId(85L);
        job.setCandidateIndex(1);
        job.setCandidateKey("candidate-key");

        CreativeRenderRequest request = request();

        when(jobService.claimNext("media-worker-1"))
                .thenReturn(job);
        when(jobService.deserializeCreativeRenderRequest(job))
                .thenReturn(request);
        when(mediaWorkerClient.renderCreative(request))
                .thenReturn(
                        new MediaWorkerResponse(
                                "generated/videos/candidate.mp4",
                                115
                        )
                );

        MediaProcessingJobProcessor processor =
                new MediaProcessingJobProcessor(
                        jobService,
                        assemblyDataService,
                        assemblyEngine,
                        mediaWorkerClient,
                        videoService,
                        qualityService,
                        publicationService,
                        trackingService,
                        logService,
                        new MediaRetryProperties(3, 10)
                );

        processor.processNext();

        verify(mediaWorkerClient).renderCreative(request);
        verify(jobService).complete(
                501L,
                "generated/videos/candidate.mp4",
                115
        );
        verifyNoInteractions(assemblyDataService, assemblyEngine);
    }

    @Test
    void retriedRevisionBoundCreativeJobReusesValidatedMP4WithoutRerender() {
        MediaProcessingJobService jobService = mock(MediaProcessingJobService.class);
        MediaWorkerClient worker = mock(MediaWorkerClient.class);
        MediaProcessingJob job = new MediaProcessingJob();
        job.setId(537L);
        job.setJobType(MediaProcessingJobType.CREATIVE_RENDER);
        job.setSourceContentId(95L);
        job.setCandidateKey("source95-yuji-guilt-paradox");
        job.setRetryCount(2);
        job.setRenderRevision("b545c4f8" + "0".repeat(56));

        CreativeRenderRequest original = request();
        CreativeRenderRequest request = new CreativeRenderRequest(
                original.sourceUrl(), original.scenes(),
                "content-95-moment-hook-candidate-0-source95-rb545c4f8.mp4",
                original.imageFramingPolicy(), original.videoFramingPolicy(),
                original.outputFrameRate(), original.narrationPlaybackRate()
        );
        when(jobService.claimNext("media-worker-1")).thenReturn(job);
        when(jobService.deserializeCreativeRenderRequest(job)).thenReturn(request);
        when(worker.inspectExistingCreativeRender(request))
                .thenReturn(new MediaWorkerResponse(
                        "generated/videos/content-95-moment-hook-candidate-0-source95-rb545c4f8.mp4",
                        92
                ));

        MediaProcessingJobProcessor processor = new MediaProcessingJobProcessor(
                jobService, mock(MediaAssemblyDataService.class),
                mock(FfmpegVideoAssemblyEngine.class), worker,
                mock(VideoService.class), mock(VideoQualityService.class),
                mock(PublicationService.class), mock(ProductionJobTrackingService.class),
                mock(ProductionJobLogService.class), new MediaRetryProperties(3, 10)
        );
        processor.processNext();

        verify(worker).inspectExistingCreativeRender(request);
        verify(worker, never()).renderCreative(any());
        verify(jobService).complete(
                537L,
                "generated/videos/content-95-moment-hook-candidate-0-source95-rb545c4f8.mp4",
                92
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
                "candidate.mp4",
                "FIT_BLUR",
                "SCENE",
                "24000/1001",
                1.0
        );
    }
}
