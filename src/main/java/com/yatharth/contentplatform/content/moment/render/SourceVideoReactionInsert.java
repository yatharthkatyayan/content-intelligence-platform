package com.yatharth.contentplatform.content.moment.render;

/**
 * A moving picture from the same authoritative source, overlaid on an
 * uninterrupted PLAY_SOURCE original-audio scene. All clocks are source-absolute.
 */
public record SourceVideoReactionInsert(
        Integer sceneOrder,
        Double destinationStartTimeSeconds,
        Double destinationEndTimeSeconds,
        Double visualSourceStartTimeSeconds,
        String framing
) {
}
