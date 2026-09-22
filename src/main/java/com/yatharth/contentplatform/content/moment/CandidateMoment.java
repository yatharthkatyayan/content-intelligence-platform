package com.yatharth.contentplatform.content.moment;

import java.util.List;

public record CandidateMoment(
        List<Long> segmentIds,
        String reason,
        String storyAngle,
        Integer interestScore
) {
}