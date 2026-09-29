package com.yatharth.contentplatform.content.anime.moment.editorial;

import java.time.Instant;
import java.util.List;

public record AnimeMomentHookEditorialPackageResponse(
        Long sourceContentId,
        String sourceFingerprint,
        String contextFingerprint,
        String packageVersion,
        String model,
        int candidateCount,
        List<AnimeMomentHookEditorialPackageSubmission.Candidate> candidates,
        Instant createdAt,
        Instant updatedAt
) {
}
