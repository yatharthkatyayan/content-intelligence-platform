package com.yatharth.contentplatform.content.anime.moment.editorial;

import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1/anime-source-content")
@RequiredArgsConstructor
public class AnimeMomentHookEditorialPackageController {

    private final AnimeMomentHookEditorialPackageService service;

    @PostMapping("/{sourceContentId}/moment-hook-candidates")
    @ResponseStatus(HttpStatus.ACCEPTED)
    public AnimeMomentHookEditorialPackageResponse submit(
            @PathVariable Long sourceContentId,
            @RequestBody AnimeMomentHookEditorialPackageSubmission submission
    ) {
        return service.submit(sourceContentId, submission);
    }

    @GetMapping("/{sourceContentId}/moment-hook-candidates")
    public AnimeMomentHookEditorialPackageResponse getCurrent(
            @PathVariable Long sourceContentId
    ) {
        return service.getCurrent(sourceContentId);
    }
}
