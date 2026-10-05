package com.yatharth.contentplatform.source.anime.transcript.verification;

import java.util.List;

/**
 * Immutable full-episode WhisperX export used by the external transcript
 * verification pass.
 *
 * WhisperX remains authoritative for word identity/order/timing. Existing
 * sparse corrections are exposed only as context so the next phase can replace
 * them with a complete verified transcript artifact without losing prior work.
 */
public record AnimeDubTranscriptVerificationContext(
        String verificationContextVersion,
        String rawTranscriptFingerprint,
        String currentEffectiveTranscriptFingerprint,
        Long sourceContentId,
        String sourceTitle,
        String sourceFingerprint,
        String configFingerprint,
        String analysisProxyArtifactId,
        String analysisProxyConfigFingerprint,
        double analysisProxyDurationSeconds,
        double episodeDurationSeconds,
        Double transcriptWindowStartTimeSeconds,
        Double transcriptWindowEndTimeSeconds,
        Integer audioStreamIndex,
        String language,
        String engine,
        String modelName,
        int wordCount,
        int existingCorrectionCount,
        String rawText,
        String currentEffectiveText,
        List<Word> words
) {

    public record Word(
            int wordIndex,
            String originalText,
            String currentEffectiveText,
            double startTimeSeconds,
            double endTimeSeconds,
            Double whisperConfidence,
            boolean existingCorrection,
            Double existingCorrectionConfidence,
            String existingCorrectionReason,
            String existingCorrectionModel
    ) {
    }
}
