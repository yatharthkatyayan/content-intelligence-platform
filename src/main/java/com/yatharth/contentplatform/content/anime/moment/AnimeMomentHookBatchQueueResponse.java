package com.yatharth.contentplatform.content.anime.moment;

import java.util.List;

public record AnimeMomentHookBatchQueueResponse(
        Long sourceContentId,
        int discoveredCandidateCount,
        int queuedOrExistingCount,
        int planningFailedCount,
        List<AnimeMomentHookCandidateQueueResult> candidates
) {
}
