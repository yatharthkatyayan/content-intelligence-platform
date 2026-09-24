package com.yatharth.contentplatform.content.anime.moment;

import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1/anime-source-content")
@RequiredArgsConstructor
public class AnimeMomentHookController {

    private final AnimeMomentHookPipelineService pipelineService;

    @PostMapping("/{sourceContentId}/moment-hook/plan")
    public AnimeMomentHookPlanResponse createMomentHookPlan(
            @PathVariable Long sourceContentId
    ) {

        return pipelineService.createPlan(
                sourceContentId
        );
    }
}