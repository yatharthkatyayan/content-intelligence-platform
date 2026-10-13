package com.yatharth.contentplatform.content.anime.moment.creative.finalplan;

import java.util.List;

/**
 * Final external editorial decision authored after reviewing the actual candidate footage.
 *
 * GPT/ChatGPT owns the final editorial content. WhisperX remains authoritative for source
 * dialogue word timing. For SOURCE_AUDIO scenes, every visible caption word must be supplied
 * as an explicitly verified Whisper-timed word so Java can reject uncertain or stale text
 * before rendering.
 */
public record AnimeMomentHookFinalEditorialPlanSubmission(
        String sourceFingerprint,
        String contextFingerprint,
        String candidateKey,
        Integer targetShortSeconds,
        Double storyStartSeconds,
        Double storyEndSeconds,
        String editorialSummary,
        String revisionReason,
        List<Scene> scenes
) {

    public record Scene(
            Integer order,
            String type,
            Double sourceStartTimeSeconds,
            Double sourceEndTimeSeconds,
            Double sourceFrameTimeSeconds,
            Integer durationSeconds,
            String narrationText,
            String captionStyle,
            String framing,
            String storyPurpose,
            Boolean intentionalPartialStart,
            Boolean intentionalPartialEnd,
            List<VerifiedSourceWord> sourceDialogueWords,
            SourceReactionInsert videoReactionInsert,
            List<ManualShotEdit> videoShotEdits,
            String pictureGrade
    ) {
        /** Previous canonical record constructor remains source-compatible. */
        public Scene(
                Integer order, String type, Double sourceStartTimeSeconds,
                Double sourceEndTimeSeconds, Double sourceFrameTimeSeconds,
                Integer durationSeconds, String narrationText, String captionStyle,
                String framing, String storyPurpose, Boolean intentionalPartialStart,
                Boolean intentionalPartialEnd, List<VerifiedSourceWord> sourceDialogueWords,
                SourceReactionInsert videoReactionInsert, List<ManualShotEdit> videoShotEdits
        ) {
            this(order, type, sourceStartTimeSeconds, sourceEndTimeSeconds,
                    sourceFrameTimeSeconds, durationSeconds, narrationText,
                    captionStyle, framing, storyPurpose, intentionalPartialStart,
                    intentionalPartialEnd, sourceDialogueWords,
                    videoReactionInsert, videoShotEdits, null);
        }

        /** The Step17D external reaction-scene wire format remains valid. */
        public Scene(
                Integer order, String type, Double sourceStartTimeSeconds,
                Double sourceEndTimeSeconds, Double sourceFrameTimeSeconds,
                Integer durationSeconds, String narrationText, String captionStyle,
                String framing, String storyPurpose, Boolean intentionalPartialStart,
                Boolean intentionalPartialEnd, List<VerifiedSourceWord> sourceDialogueWords,
                SourceReactionInsert videoReactionInsert
        ) {
            this(order, type, sourceStartTimeSeconds, sourceEndTimeSeconds,
                    sourceFrameTimeSeconds, durationSeconds, narrationText,
                    captionStyle, framing, storyPurpose, intentionalPartialStart,
                    intentionalPartialEnd, sourceDialogueWords, videoReactionInsert, null);
        }
        /** Existing persisted submission and callers remain compatible. */
        public Scene(
                Integer order, String type, Double sourceStartTimeSeconds,
                Double sourceEndTimeSeconds, Double sourceFrameTimeSeconds,
                Integer durationSeconds, String narrationText, String captionStyle,
                String framing, String storyPurpose, Boolean intentionalPartialStart,
                Boolean intentionalPartialEnd, List<VerifiedSourceWord> sourceDialogueWords
        ) {
            this(order, type, sourceStartTimeSeconds, sourceEndTimeSeconds,
                    sourceFrameTimeSeconds, durationSeconds, narrationText,
                    captionStyle, framing, storyPurpose, intentionalPartialStart,
                    intentionalPartialEnd, sourceDialogueWords, null, null);
        }
        /** Backward-compatible constructor for legacy tests/debug code. */
        public Scene(
                Integer order,
                String type,
                Double sourceStartTimeSeconds,
                Double sourceEndTimeSeconds,
                Double sourceFrameTimeSeconds,
                Integer durationSeconds,
                String narrationText,
                String captionStyle,
                String framing,
                String storyPurpose
        ) {
            this(
                    order,
                    type,
                    sourceStartTimeSeconds,
                    sourceEndTimeSeconds,
                    sourceFrameTimeSeconds,
                    durationSeconds,
                    narrationText,
                    captionStyle,
                    framing,
                    storyPurpose,
                    false,
                    false,
                    List.of(),
                    null,
                    null
            );
        }
    }

    /**
     * Exact approved source-absolute framing interval from the episode.
     * Full coverage of its moving source scene is required if supplied.
     * Focus is source-width-normalized, not a pixel value.
     */
    public record ManualShotEdit(
            Double startTimeSeconds,
            Double endTimeSeconds,
            String framing,
            Double focusX,
            String motion
    ) {
    }

    /**
     * Additional moving picture from this exact episode, without replacing the
     * original SOURCE_AUDIO clip's audio/word clocks.
     */
    public record SourceReactionInsert(
            Double destinationStartTimeSeconds,
            Double destinationEndTimeSeconds,
            Double visualSourceStartTimeSeconds,
            String framing
    ) {
    }

    /**
     * GPT-verified lexical text bound to one immutable WhisperX word timing.
     *
     * originalText/start/end must exactly match the current authoritative WhisperX word.
     * verifiedText is the text that will actually be burned into the source-dialogue caption.
     */
    public record VerifiedSourceWord(
            Integer wordIndex,
            String originalText,
            String verifiedText,
            Double startTimeSeconds,
            Double endTimeSeconds,
            Double confidence,
            Boolean display,
            String reason,
            String supplementaryTokenId
    ) {
        /** Previous eight-property JSON/Java submission stays compatible. */
        public VerifiedSourceWord(
                Integer wordIndex,
                String originalText,
                String verifiedText,
                Double startTimeSeconds,
                Double endTimeSeconds,
                Double confidence,
                Boolean display,
                String reason
        ) {
            this(wordIndex, originalText, verifiedText,
                    startTimeSeconds, endTimeSeconds, confidence,
                    display, reason, null);
        }

        public VerifiedSourceWord(
                Integer wordIndex,
                String originalText,
                String verifiedText,
                Double startTimeSeconds,
                Double endTimeSeconds,
                Double confidence,
                String reason
        ) {
            this(
                    wordIndex,
                    originalText,
                    verifiedText,
                    startTimeSeconds,
                    endTimeSeconds,
                    confidence,
                    true,
                    reason,
                    null
            );
        }
    }
}
