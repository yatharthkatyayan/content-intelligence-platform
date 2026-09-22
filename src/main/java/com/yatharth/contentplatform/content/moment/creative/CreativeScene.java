package com.yatharth.contentplatform.content.moment.creative;

import java.util.List;

public record CreativeScene(
        Integer order,
        String type,
        Integer durationSeconds,

        List<Long> segmentIds,
        Long sourceSegmentId,
        String scriptTextRef,
        String voiceoverText,
        String captionText,
        Boolean blurBackground,
        String captionStyle,

        Integer sourceStartWordIndex,
        Integer sourceEndWordIndex,

        String sourceStartWord,
        String sourceEndWord,

        Double sourceStartTimeSeconds,
        Double sourceEndTimeSeconds,

        String sourceText,

        Integer freezeWordIndex,
        String freezeWord,
        Double freezeTimeSeconds,

        CreativeVisual visual
) {

    public CreativeScene(
            Integer order,
            String type,
            Integer durationSeconds,
            List<Long> segmentIds,
            Long sourceSegmentId,
            String scriptTextRef,
            String voiceoverText,
            String captionText,
            Boolean blurBackground,
            String captionStyle
    ) {
        this(
                order,
                type,
                durationSeconds,
                segmentIds,
                sourceSegmentId,
                scriptTextRef,
                voiceoverText,
                captionText,
                blurBackground,
                captionStyle,
                null,
                null,
                null,
                null,
                null,
                null,
                null,
                null,
                null,
                null,
                null
        );
    }

    public CreativeScene withResolvedSourceTiming(
            Double resolvedStartTimeSeconds,
            Double resolvedEndTimeSeconds,
            Double resolvedFreezeTimeSeconds
    ) {
        return new CreativeScene(
                order,
                type,
                durationSeconds,
                segmentIds,
                sourceSegmentId,
                scriptTextRef,
                voiceoverText,
                captionText,
                blurBackground,
                captionStyle,
                sourceStartWordIndex,
                sourceEndWordIndex,
                sourceStartWord,
                sourceEndWord,
                resolvedStartTimeSeconds,
                resolvedEndTimeSeconds,
                sourceText,
                freezeWordIndex,
                freezeWord,
                resolvedFreezeTimeSeconds,
                visual
        );
    }

    public CreativeScene withVisual(
            CreativeVisual resolvedVisual
    ) {
        return new CreativeScene(
                order,
                type,
                durationSeconds,
                segmentIds,
                sourceSegmentId,
                scriptTextRef,
                voiceoverText,
                captionText,
                blurBackground,
                captionStyle,
                sourceStartWordIndex,
                sourceEndWordIndex,
                sourceStartWord,
                sourceEndWord,
                sourceStartTimeSeconds,
                sourceEndTimeSeconds,
                sourceText,
                freezeWordIndex,
                freezeWord,
                freezeTimeSeconds,
                resolvedVisual
        );
    }
}
