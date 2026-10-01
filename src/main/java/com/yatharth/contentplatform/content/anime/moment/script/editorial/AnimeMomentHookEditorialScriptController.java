package com.yatharth.contentplatform.content.anime.moment.script.editorial;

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
public class AnimeMomentHookEditorialScriptController {

    private final AnimeMomentHookEditorialScriptService service;

    @PostMapping("/{sourceContentId}/moment-hook-scripts")
    @ResponseStatus(HttpStatus.ACCEPTED)
    public AnimeMomentHookEditorialScriptResponse submit(
            @PathVariable Long sourceContentId,
            @RequestBody AnimeMomentHookEditorialScriptSubmission submission
    ) {
        return service.submit(sourceContentId, submission);
    }

    @GetMapping("/{sourceContentId}/moment-hook-scripts/{candidateKey}")
    public AnimeMomentHookEditorialScriptResponse getCurrent(
            @PathVariable Long sourceContentId,
            @PathVariable String candidateKey
    ) {
        return service.getCurrent(sourceContentId, candidateKey);
    }

    @GetMapping("/{sourceContentId}/moment-hook-scripts")
    public List<AnimeMomentHookEditorialScriptResponse> getAllCurrent(
            @PathVariable Long sourceContentId
    ) {
        return service.getAllCurrent(sourceContentId);
    }
}
