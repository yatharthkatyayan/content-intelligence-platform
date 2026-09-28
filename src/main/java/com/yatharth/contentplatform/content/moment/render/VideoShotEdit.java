package com.yatharth.contentplatform.content.moment.render;

public record VideoShotEdit(
        Integer sceneOrder,
        Double startTimeSeconds,
        Double endTimeSeconds,
        String framing,
        String motion,
        Integer faceCount,
        Double focusX,
        Double confidence
) {
}
