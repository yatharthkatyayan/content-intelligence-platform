package com.yatharth.contentplatform.source.anime.proxy;

import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/v1/anime-source-content/{sourceContentId}/analysis-proxy/remote-access")
@RequiredArgsConstructor
public class AnalysisProxyRemoteAccessController {
    private final AnalysisProxyRemoteAccessService service;

    @PostMapping
    public AnalysisProxyRemoteAccessResponse ensure(@PathVariable Long sourceContentId) {
        return service.ensure(sourceContentId);
    }

    @GetMapping
    public AnalysisProxyRemoteAccessResponse get(@PathVariable Long sourceContentId) {
        return service.get(sourceContentId);
    }

    @DeleteMapping
    public AnalysisProxyRemoteAccessResponse delete(@PathVariable Long sourceContentId) {
        return service.delete(sourceContentId);
    }
}
