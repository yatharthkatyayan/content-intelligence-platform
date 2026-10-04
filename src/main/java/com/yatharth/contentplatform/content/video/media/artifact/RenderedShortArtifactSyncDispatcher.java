package com.yatharth.contentplatform.content.video.media.artifact;

import lombok.RequiredArgsConstructor;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Service;

@Service
@RequiredArgsConstructor
public class RenderedShortArtifactSyncDispatcher {

    private final RenderedShortArtifactService artifactService;

    @Scheduled(
            fixedDelayString = "$" + "{content.media.rendered-access.sync-poll-ms:3000}"
    )
    public void syncNext() {
        artifactService.syncNext();
    }

    @Scheduled(
            fixedDelayString = "$" + "{content.media.rendered-access.cleanup-poll-ms:900000}"
    )
    public void cleanupNext() {
        artifactService.cleanupNext();
    }
}
