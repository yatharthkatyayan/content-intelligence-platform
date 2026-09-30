package com.yatharth.contentplatform.source.anime.transcript.verification;

import java.util.List;

public record AnimeDubTranscriptVerificationResponse(
        Long sourceContentId,
        String sourceFingerprint,
        String configFingerprint,
        String rawTranscriptFingerprint,
        String verificationVersion,
        String model,
        AnimeDubTranscriptVerificationStatus status,
        boolean readyForProduction,
        int wordCount,
        int spanCount,
        int correctedSpanCount,
        int suppressedSpanCount,
        int ambiguousSpanCount,
        String verifiedTranscriptFingerprint,
        String verifiedText,
        List<VerifiedSpan> spans
) {

    public record VerifiedSpan(
            int order,
            int startWordIndex,
            int endWordIndex,
            double startTimeSeconds,
            double endTimeSeconds,
            AnimeDubTranscriptVerificationSpanStatus status,
            Double confidence,
            String reason,
            List<WhisperWord> whisperWords,
            List<String> verifiedWords
    ) {
    }

    public record WhisperWord(
            int wordIndex,
            String originalText,
            double startTimeSeconds,
            double endTimeSeconds,
            Double whisperConfidence
    ) {
    }
}
