package com.yatharth.contentplatform.content.anime.moment.creative.finalplan;

import java.util.List;

/**
 * Focused handoff payload for GPT/ChatGPT source-caption verification.
 * It contains only SOURCE_AUDIO scenes plus a small amount of adjacent WhisperX context.
 */
public record AnimeMomentHookCaptionVerificationContext(
        Long sourceContentId,
        String sourceFingerprint,
        String transcriptionConfigFingerprint,
        String contextFingerprint,
        String candidateKey,
        String finalPlanVersion,
        List<SourceScene> sourceScenes
) {
    public record SourceScene(
            Integer order,
            double plannedStartTimeSeconds,
            double plannedEndTimeSeconds,
            String storyPurpose,
            List<Word> precedingContext,
            List<Word> sceneWords,
            List<Word> followingContext,
            boolean likelyPartialStart,
            boolean likelyPartialEnd,
            String boundaryNote
    ) {
    }

    public record Word(
            int wordIndex,
            String originalText,
            String effectiveText,
            double startTimeSeconds,
            double endTimeSeconds,
            Double whisperConfidence,
            boolean corrected,
            Double correctionConfidence,
            String correctionReason,
            String correctionModel
    ) {
    }
}
