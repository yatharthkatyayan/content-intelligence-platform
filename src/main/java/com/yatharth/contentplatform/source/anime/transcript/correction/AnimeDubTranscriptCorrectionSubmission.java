package com.yatharth.contentplatform.source.anime.transcript.correction;

import java.util.List;

public record AnimeDubTranscriptCorrectionSubmission(
        String sourceFingerprint,
        String configFingerprint,
        List<Correction> corrections
) {

    public record Correction(
            Integer wordIndex,
            String originalText,
            String correctedText,
            Double confidence,
            String reason
    ) {
    }
}
