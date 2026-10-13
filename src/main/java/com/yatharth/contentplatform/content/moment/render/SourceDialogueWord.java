package com.yatharth.contentplatform.content.moment.render;

/**
 * One original-source dialogue token with genuine absolute source timing.
 *
 * Indexed tokens retain the authoritative raw WhisperX wordIndex; previously
 * omitted but independently verified actor words use supplementaryTokenId.
 * Never invent global WhisperX indexes for P03 supplementary dialogue.
 *
 * The renderer validates exactly one identity. Older indexed serialized jobs
 * remain compatible because supplementaryTokenId is optional.
 */
public record SourceDialogueWord(
        Integer wordIndex,
        String text,
        double startTimeSeconds,
        double endTimeSeconds,
        Double confidence,
        Boolean verified,
        String supplementaryTokenId
) {
    public SourceDialogueWord {
        if ((wordIndex == null) == (supplementaryTokenId == null)) {
            throw new IllegalArgumentException(
                    "Source word requires either raw wordIndex or supplementaryTokenId"
            );
        }
        if (wordIndex != null && wordIndex < 0) {
            throw new IllegalArgumentException("Raw wordIndex cannot be negative");
        }
        if (supplementaryTokenId != null
                && (supplementaryTokenId.isBlank()
                || supplementaryTokenId.length() > 160
                || !Boolean.TRUE.equals(verified))) {
            throw new IllegalArgumentException(
                    "Supplementary actor word needs bounded identity and verified=true"
            );
        }
        if (text == null || text.isBlank()
                || !Double.isFinite(startTimeSeconds)
                || !Double.isFinite(endTimeSeconds)
                || startTimeSeconds < 0.0
                || endTimeSeconds <= startTimeSeconds) {
            throw new IllegalArgumentException("Invalid source actor word or native timing");
        }
    }

    /** Backward-compatible existing indexed word factory. */
    public SourceDialogueWord(
            int wordIndex, String text, double startTimeSeconds,
            double endTimeSeconds, Double confidence, Boolean verified
    ) {
        this(wordIndex, text, startTimeSeconds, endTimeSeconds, confidence, verified, null);
    }

    public SourceDialogueWord(
            int wordIndex, String text, double startTimeSeconds,
            double endTimeSeconds, Double confidence
    ) {
        this(wordIndex, text, startTimeSeconds, endTimeSeconds, confidence, false, null);
    }

    public static SourceDialogueWord supplementary(
            String tokenId, String text, double startTimeSeconds,
            double endTimeSeconds, Double confidence
    ) {
        return new SourceDialogueWord(
                null, text, startTimeSeconds, endTimeSeconds,
                confidence, true, tokenId
        );
    }
}
