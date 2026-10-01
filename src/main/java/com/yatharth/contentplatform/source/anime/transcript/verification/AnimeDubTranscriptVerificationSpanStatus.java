package com.yatharth.contentplatform.source.anime.transcript.verification;

/**
 * Result of externally verifying one contiguous span of WhisperX words.
 */
public enum AnimeDubTranscriptVerificationSpanStatus {
    VERIFIED_UNCHANGED,
    VERIFIED_CORRECTED,
    SUPPRESSED_NON_SPEECH,
    AMBIGUOUS
}
