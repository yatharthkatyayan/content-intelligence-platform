package com.yatharth.contentplatform.content.moment.creative;

public record CreativeVisual(
        CreativeVisualType type,
        String source,
        CreativeFramingMode framing,
        CreativeImageMotion motion,
        String pictureGrade
) {

    /** Preserve previous constructors and source/image pipeline contracts. */
    public CreativeVisual(
            CreativeVisualType type,
            String source,
            CreativeFramingMode framing,
            CreativeImageMotion motion
    ) {
        this(type, source, framing, motion, null);
    }

    public static CreativeVisual image(
            String source,
            CreativeFramingMode framing,
            CreativeImageMotion motion
    ) {
        return new CreativeVisual(
                CreativeVisualType.IMAGE,
                source,
                framing,
                motion
        );
    }
}
