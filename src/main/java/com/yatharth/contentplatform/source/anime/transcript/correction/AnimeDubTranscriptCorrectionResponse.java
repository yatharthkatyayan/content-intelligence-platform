package com.yatharth.contentplatform.source.anime.transcript.correction;

public record AnimeDubTranscriptCorrectionResponse(
        Long sourceContentId,
        String sourceFingerprint,
        String configFingerprint,
        String model,
        int correctionCount
) {
}
