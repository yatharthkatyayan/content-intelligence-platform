package com.yatharth.contentplatform.content.anime.moment.script.editorial;

import java.time.Instant;

public record AnimeMomentHookEditorialScriptResponse(
        Long sourceContentId,
        String sourceFingerprint,
        String contextFingerprint,
        String candidateKey,
        String editorialPackageVersion,
        String scriptVersion,
        String model,
        Integer targetShortSeconds,
        AnimeMomentHookEditorialScriptSubmission script,
        Instant createdAt,
        Instant updatedAt
) {
}
