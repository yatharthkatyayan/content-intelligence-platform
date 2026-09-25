package com.yatharth.contentplatform.content.anime.moment.creative;

import java.util.List;

public record AnimeSourceWindow(
        String id,
        String type,
        double startTimeSeconds,
        double endTimeSeconds,
        List<Long> segmentIds,
        String transcript,
        String previousDialogue,
        String nextDialogue
) {
}
