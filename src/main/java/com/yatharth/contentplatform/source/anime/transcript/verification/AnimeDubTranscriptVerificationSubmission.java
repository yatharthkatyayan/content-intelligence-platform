package com.yatharth.contentplatform.source.anime.transcript.verification;

import java.util.List;

/**
 * Complete external verification submission for one immutable WhisperX transcript.
 *
 * The spans must cover every WhisperX word exactly once, in transcript order.
 * Timing is intentionally omitted: Java derives it from the authoritative WhisperX
 * word indexes so an external verifier can never invent or shift timestamps.
 */
public record AnimeDubTranscriptVerificationSubmission(
        String sourceFingerprint,
        String configFingerprint,
        String rawTranscriptFingerprint,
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
