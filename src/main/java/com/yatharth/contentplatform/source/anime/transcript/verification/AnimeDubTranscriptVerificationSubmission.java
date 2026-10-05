package com.yatharth.contentplatform.source.anime.transcript.verification;

import java.util.List;

/**
 * Complete external verification submission for one immutable WhisperX transcript.
 *
 * The spans must cover every WhisperX word exactly once, in transcript order.
 * reviewedWordIndexes must also explicitly enumerate every WhisperX word exactly
 * once so the reviewer attests that every word was individually checked against
 * the persisted analysis-proxy audio. reviewPassCount must be at least two.
 *
 * Timing is intentionally omitted: Java derives it from the authoritative WhisperX
 * word indexes so an external verifier can never invent or shift timestamps.
 */
public record AnimeDubTranscriptVerificationSubmission(
        String sourceFingerprint,
        String configFingerprint,
        String rawTranscriptFingerprint,
        String audioReviewArtifactId,
        String audioReviewModel,
        Integer reviewPassCount,
        List<Integer> reviewedWordIndexes,
        List<Span> spans
) {

    public record Span(
            Integer startWordIndex,
            Integer endWordIndex,
            List<String> originalWords,
            List<String> verifiedWords,
            AnimeDubTranscriptVerificationSpanStatus status,
            Double confidence,
            String reason
    ) {
    }
}
