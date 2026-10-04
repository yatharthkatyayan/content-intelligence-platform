package com.yatharth.contentplatform.source.anime.transcript.verification;

import com.yatharth.contentplatform.source.anime.workflow.AnimeEpisodeWorkflowService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1/anime-source-content")
@RequiredArgsConstructor
public class AnimeDubTranscriptVerificationController {

    private final AnimeDubTranscriptVerificationContextService contextService;
    private final AnimeDubTranscriptVerificationService verificationService;
    private final AnimeEpisodeWorkflowService workflowService;

    @GetMapping("/{sourceContentId}/dub-transcript/verification-context")
    public AnimeDubTranscriptVerificationContext getVerificationContext(
            @PathVariable Long sourceContentId
    ) {
        return contextService.get(sourceContentId);
    }

    @PostMapping("/{sourceContentId}/dub-transcript/verification")
    public AnimeDubTranscriptVerificationResponse submitVerification(
            @PathVariable Long sourceContentId,
            @RequestBody AnimeDubTranscriptVerificationSubmission submission
    ) {
        AnimeDubTranscriptVerificationResponse response =
                verificationService.submit(sourceContentId, submission);
        if (response.readyForProduction()) {
            workflowService.recordTranscriptVerificationReady(sourceContentId);
        }
        return response;
    }

    @GetMapping("/{sourceContentId}/dub-transcript/verification")
    public AnimeDubTranscriptVerificationResponse getCurrentVerification(
            @PathVariable Long sourceContentId
    ) {
        return verificationService.getCurrent(sourceContentId);
    }
}
