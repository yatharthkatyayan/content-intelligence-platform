package com.yatharth.contentplatform.content.admin.anime.dto;

import com.yatharth.contentplatform.content.video.media.MediaProcessingJobStatus;

import java.util.List;

public record AdminAnimeCandidateResponse(
        Integer candidateIndex,
        String candidateKey,
        Integer interestScore,
        String reason,
        String storyAngle,
        List<Long> segmentIds,
        Long mediaJobId,
        MediaProcessingJobStatus mediaStatus,
        Integer retryCount,
        String outputFilePath,
        Integer durationSeconds,
        String mediaError
) {
}
