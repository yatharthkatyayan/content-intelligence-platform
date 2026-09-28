package com.yatharth.contentplatform.content.anime.moment.story;

public record AnimeMomentHookStoryBeat(
        Integer order,
        String type,
        String role,
        Long startSegmentId,
        Long endSegmentId,
        String summary,
        String editorialIntent
) {
}
