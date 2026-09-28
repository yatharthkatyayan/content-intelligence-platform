package com.yatharth.contentplatform.content.anime.moment;

import com.yatharth.contentplatform.content.moment.CandidateMoment;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobStatus;

public record AnimeMomentHookCandidateQueueResult(
        int candidateIndex,
        CandidateMoment candidate,
        String candidateKey,
        Long mediaJobId,
        MediaProcessingJobStatus mediaStatus,
        String outputName,
        String planningError,
        boolean retryablePlanningError
) {

    public boolean planningSucceeded() {
        return planningError == null;
    }
}
