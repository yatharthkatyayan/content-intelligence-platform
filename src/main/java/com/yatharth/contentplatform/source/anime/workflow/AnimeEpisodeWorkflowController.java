package com.yatharth.contentplatform.source.anime.workflow;

import com.yatharth.contentplatform.content.video.media.MediaProcessingJobService;
import com.yatharth.contentplatform.source.anime.intelligence.AnimeEpisodeIntelligenceHandoffService;
import com.yatharth.contentplatform.source.anime.intelligence.AnimeEpisodeIntelligenceResult;
import com.yatharth.contentplatform.source.anime.transcript.verification.AnimeDubTranscriptVerificationService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api/v1/anime-source-content")
@RequiredArgsConstructor
public class AnimeEpisodeWorkflowController {

    private final AnimeEpisodeWorkflowService workflowService;
    private final MediaProcessingJobService mediaProcessingJobService;
    private final AnimeEpisodeIntelligenceHandoffService intelligenceHandoffService;
    private final AnimeDubTranscriptVerificationService transcriptVerificationService;

    /**
     * Stage 1: analysis proxy + audio preprocessing + video preprocessing
     * + caption validation + Episode Intelligence.
     *
     * Kept as /process for backward compatibility, but it now intentionally
     * stops at PREPROCESSING_COMPLETED after durable Episode Intelligence instead
     * of automatically entering candidate creative planning/rendering.
     */
    @PostMapping("/{sourceContentId}/process")
    @ResponseStatus(HttpStatus.ACCEPTED)
    public AnimeEpisodeWorkflowResponse startLegacyProcess(
            @PathVariable Long sourceContentId
    ) {
        return workflowService.startPreprocessing(sourceContentId);
    }

    @PostMapping("/{sourceContentId}/preprocess")
    @ResponseStatus(HttpStatus.ACCEPTED)
    public AnimeEpisodeWorkflowResponse startPreprocessing(
            @PathVariable Long sourceContentId
    ) {
        return workflowService.startPreprocessing(sourceContentId);
    }

    @PostMapping("/preprocess-batch")
    @ResponseStatus(HttpStatus.ACCEPTED)
    public List<AnimeEpisodeWorkflowResponse> startPreprocessingBatch(
            @RequestBody List<Long> sourceContentIds
    ) {
        return workflowService.startPreprocessingBatch(sourceContentIds);
    }

    /**
     * External editorial hand-off for Episode Intelligence.
     *
     * When content.anime.intelligence.provider=EXTERNAL, Stage 1 pauses at
     * EPISODE_INTELLIGENCE with WAITING_FOR_INTELLIGENCE. The externally
     * generated result is validated and cached against the local source
     * fingerprint before the workflow becomes READY.
     */
    @PostMapping("/{sourceContentId}/episode-intelligence")
    public AnimeEpisodeWorkflowResponse submitEpisodeIntelligence(
            @PathVariable Long sourceContentId,
            @RequestBody AnimeEpisodeIntelligenceResult result
    ) {
        return intelligenceHandoffService.submit(
                sourceContentId,
                result
        );
    }

    /**
     * Stage 2: candidate discovery/planning + persistent creative rendering.
     * Requires Stage 1 to be fully complete.
     */
    @PostMapping("/{sourceContentId}/creative")
    @ResponseStatus(HttpStatus.ACCEPTED)
    public AnimeEpisodeWorkflowResponse startCreative(
            @PathVariable Long sourceContentId
    ) {
        transcriptVerificationService.getReady(sourceContentId);

        // Explicit creative start always enters a fast reconciliation pass first.
        // Healthy jobs are reused; errored jobs are freshly replanned before they
        // are allowed back into the render queue.
        return workflowService.startCreative(sourceContentId);
    }

    /**
     * Stops automatic retries/polling. An in-flight worker call is allowed to
     * finish, but no new workflow/media retry will be claimed afterwards.
     */
    @PostMapping("/{sourceContentId}/pause")
    public AnimeEpisodeWorkflowResponse pause(
            @PathVariable Long sourceContentId
    ) {
        workflowService.pause(sourceContentId);
        mediaProcessingJobService.pauseCreativeJobsForSource(sourceContentId);
        return workflowService.get(sourceContentId);
    }

    @GetMapping("/{sourceContentId}/process")
    public AnimeEpisodeWorkflowResponse status(
            @PathVariable Long sourceContentId
    ) {
        return workflowService.get(sourceContentId);
    }
}


