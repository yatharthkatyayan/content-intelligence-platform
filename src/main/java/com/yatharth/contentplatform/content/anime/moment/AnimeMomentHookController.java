package com.yatharth.contentplatform.content.anime.moment;

import lombok.RequiredArgsConstructor;
import com.yatharth.contentplatform.content.anime.moment.creative.editorial.AnimeMomentHookEditorialCreativeTimeline;
import com.yatharth.contentplatform.content.anime.moment.creative.editorial.AnimeMomentHookEditorialCreativePlanMaterialization;
import com.yatharth.contentplatform.content.anime.moment.creative.finalplan.AnimeMomentHookFinalEditorialPlanMaterialization;
import com.yatharth.contentplatform.content.anime.moment.script.editorial.AnimeMomentHookEditorialScriptMaterialization;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobResponse;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobStatus;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobService;
import com.yatharth.contentplatform.source.anime.transcript.verification.AnimeDubTranscriptVerificationService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api/v1/anime-source-content")
@RequiredArgsConstructor
public class AnimeMomentHookController {

    private final AnimeMomentHookPipelineService pipelineService;
    private final AnimeMomentHookBatchProductionService batchProductionService;
    private final MediaProcessingJobService mediaProcessingJobService;
    private final AnimeDubTranscriptVerificationService transcriptVerificationService;

    @PostMapping("/{sourceContentId}/moment-hook/plan")
    public AnimeMomentHookPlanResponse createMomentHookPlan(
            @PathVariable Long sourceContentId
    ) {

        return pipelineService.createPlan(
                sourceContentId
        );
    }

    @GetMapping("/{sourceContentId}/moment-hook/materialized-candidates")
    public List<AnimeMomentHookCandidateDefinition> getMaterializedMomentHookCandidates(
            @PathVariable Long sourceContentId
    ) {
        return pipelineService.discoverCandidateDefinitions(
                sourceContentId
        );
    }

    @GetMapping("/{sourceContentId}/moment-hook/materialized-scripts")
    public List<AnimeMomentHookEditorialScriptMaterialization> getMaterializedMomentHookScripts(
            @PathVariable Long sourceContentId
    ) {
        return pipelineService.materializeEditorialScripts(
                sourceContentId
        );
    }


    @GetMapping("/{sourceContentId}/moment-hook/materialized-creative-timelines")
    public List<AnimeMomentHookEditorialCreativeTimeline> getMaterializedMomentHookCreativeTimelines(
            @PathVariable Long sourceContentId
    ) {
        return pipelineService.materializeEditorialCreativeTimelines(
                sourceContentId
        );
    }


    @PostMapping("/{sourceContentId}/moment-hook/editorial-creative-plan-preview")
    public List<AnimeMomentHookEditorialCreativePlanMaterialization> previewEditorialMomentHookCreativePlans(
            @PathVariable Long sourceContentId
    ) {
        return pipelineService.materializeEditorialCreativePlans(
                sourceContentId
        );
    }

    @PostMapping("/{sourceContentId}/moment-hook/editorial-creative-plan-preview/{candidateKey}")
    public AnimeMomentHookEditorialCreativePlanMaterialization previewEditorialMomentHookCreativePlan(
            @PathVariable Long sourceContentId,
            @PathVariable String candidateKey
    ) {
        return pipelineService.materializeEditorialCreativePlan(
                sourceContentId,
                candidateKey
        );
    }

    @GetMapping("/{sourceContentId}/moment-hook/final-editorial-plan-preview/{candidateKey}")
    public AnimeMomentHookFinalEditorialPlanMaterialization previewFinalEditorialMomentHookPlan(
            @PathVariable Long sourceContentId,
            @PathVariable String candidateKey
    ) {
        return pipelineService.materializeFinalEditorialPlan(
                sourceContentId,
                candidateKey
        );
    }

    @GetMapping("/{sourceContentId}/moment-hook/jobs")
    public List<MediaProcessingJobResponse> getMomentHookJobs(
            @PathVariable Long sourceContentId,
            @RequestParam(required = false) MediaProcessingJobStatus status
    ) {
        return mediaProcessingJobService
                .findCreativeJobsForSource(sourceContentId, status)
                .stream()
                .map(MediaProcessingJobResponse::from)
                .toList();
    }

    @PostMapping("/{sourceContentId}/moment-hook/jobs/{mediaJobId}/retry")
    public MediaProcessingJobResponse retryMomentHookJob(
            @PathVariable Long sourceContentId,
            @PathVariable Long mediaJobId
    ) {
        return MediaProcessingJobResponse.from(
                mediaProcessingJobService.retryCreativeJob(
                        sourceContentId,
                        mediaJobId
                )
        );
    }

    @PostMapping("/{sourceContentId}/moment-hook/queue/{candidateKey}")
    public AnimeMomentHookCandidateQueueResult queueMomentHookCandidate(
            @PathVariable Long sourceContentId,
            @PathVariable String candidateKey,
            @RequestParam(defaultValue = "false") boolean forceReplan
    ) {
        transcriptVerificationService.getReady(sourceContentId);
        return batchProductionService.queueCandidateByKey(
                sourceContentId,
                candidateKey,
                forceReplan
        );
    }

    @PostMapping("/{sourceContentId}/moment-hook/queue-all")
    public AnimeMomentHookBatchQueueResponse queueAllMomentHookCandidates(
            @PathVariable Long sourceContentId
    ) {
        transcriptVerificationService.getReady(sourceContentId);
        return batchProductionService.queueAllCandidates(
                sourceContentId
        );
    }
}
