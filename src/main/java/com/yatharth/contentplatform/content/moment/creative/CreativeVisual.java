package com.yatharth.contentplatform.content.moment.creative;

public record CreativeVisual(
        CreativeVisualType type,
        String source,
        CreativeFramingMode framing,
        CreativeImageMotion motion
) {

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
