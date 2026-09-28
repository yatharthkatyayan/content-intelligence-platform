package com.yatharth.contentplatform.content.anime.moment.story;

import java.util.List;

public record AnimeMomentHookStoryPlan(
        Long narrativeStartSegmentId,
        Long narrativeEndSegmentId,
        String storyArc,
        List<AnimeMomentHookStoryBeat> beats
) {
}
