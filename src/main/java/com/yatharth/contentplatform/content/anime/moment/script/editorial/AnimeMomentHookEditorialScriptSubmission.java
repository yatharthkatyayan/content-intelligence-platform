package com.yatharth.contentplatform.content.anime.moment.script.editorial;

import java.util.List;

public record AnimeMomentHookEditorialScriptSubmission(
        String sourceFingerprint,
        String contextFingerprint,
        String candidateKey,
        String title,
        String openingStrategy,
        String spoilerPolicy,
        Integer targetShortSeconds,
        List<Beat> beats,
        String closingStrategy
) {

    public record Beat(
            Integer order,
            String type,
            String anchorKey,
            String afterAnchorKey,
            String beforeAnchorKey,
            String narrationText,
            String storyPurpose
    ) {
    }
}
