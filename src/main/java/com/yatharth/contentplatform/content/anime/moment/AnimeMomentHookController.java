package com.yatharth.contentplatform.content.anime.moment;

import lombok.RequiredArgsConstructor;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobResponse;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api/v1/anime-source-content")
@RequiredArgsConstructor
public class AnimeMomentHookController {

    private final AnimeMomentHookPipelineService pipelineService;
    private final AnimeMomentHookBatchProductionService batchProductionService;

    @PostMapping("/{sourceContentId}/moment-hook/plan")
    public AnimeMomentHookPlanResponse createMomentHookPlan(
            @PathVariable Long sourceContentId
    ) {

        return pipelineService.createPlan(
                sourceContentId
        );
    }

    @GetMapping("/{sourceContentId}/moment-hook/jobs")
    public List<MediaProcessingJobResponse> getMomentHookJobs(
            @PathVariable Long sourceContentId
    ) {
        return batchProductionService.jobsForSource(sourceContentId);
    }

    @PostMapping("/{sourceContentId}/moment-hook/queue-all")
    public AnimeMomentHookBatchQueueResponse queueAllMomentHookCandidates(
            @PathVariable Long sourceContentId
    ) {
        return batchProductionService.queueAllCandidates(
                sourceContentId
        );
    }
}
