package com.yatharth.contentplatform.source.anime.proxy;

import lombok.RequiredArgsConstructor;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Service;

@Service
@RequiredArgsConstructor
public class AnalysisProxyRemoteCleanupDispatcher {
    private final AnalysisProxyRemoteAccessService service;

    @Scheduled(fixedDelayString = "${content.anime.analysis-proxy.remote-cleanup-poll-ms:900000}")
    public void cleanupExpired() {
        service.cleanupExpired();
    }
}
