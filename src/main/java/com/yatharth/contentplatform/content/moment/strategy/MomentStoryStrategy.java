package com.yatharth.contentplatform.content.moment.strategy;

import java.util.List;

public record MomentStoryStrategy(
        Integer selectedCandidateIndex,
        List<Long> selectedSegmentIds,
        String coreFact,
        String hook,
        List<String> storyBeats,
        String creativeAngle,
        String openQuestion
) {
}