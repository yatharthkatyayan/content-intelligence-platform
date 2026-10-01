package com.yatharth.contentplatform.content.anime.moment.creative.finalplan;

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
public class AnimeMomentHookFinalEditorialPlanController {

    private final AnimeMomentHookFinalEditorialPlanService service;

    @PostMapping("/{sourceContentId}/moment-hook-final-editorial-plans")
    @ResponseStatus(HttpStatus.ACCEPTED)
    public AnimeMomentHookFinalEditorialPlanResponse submit(
            @PathVariable Long sourceContentId,
            @RequestBody AnimeMomentHookFinalEditorialPlanSubmission submission
    ) {
        return service.submit(sourceContentId, submission);
    }

    @GetMapping("/{sourceContentId}/moment-hook-final-editorial-plans/{candidateKey}")
    public AnimeMomentHookFinalEditorialPlanResponse getCurrent(
            @PathVariable Long sourceContentId,
            @PathVariable String candidateKey
    ) {
        return service.getCurrent(sourceContentId, candidateKey);
    }

    @GetMapping("/{sourceContentId}/moment-hook-final-editorial-plans/{candidateKey}/caption-verification-context")
    public AnimeMomentHookCaptionVerificationContext captionVerificationContext(
            @PathVariable Long sourceContentId,
            @PathVariable String candidateKey
    ) {
        return service.captionVerificationContext(sourceContentId, candidateKey);
    }

    @GetMapping("/{sourceContentId}/moment-hook-final-editorial-plans")
    public List<AnimeMomentHookFinalEditorialPlanResponse> getAllCurrent(
            @PathVariable Long sourceContentId
    ) {
        return service.getAllCurrent(sourceContentId);
    }
}
