package com.yatharth.contentplatform.content.video.quality;

import com.yatharth.contentplatform.content.video.entity.Video;
import com.yatharth.contentplatform.content.video.entity.VideoStatus;
import com.yatharth.contentplatform.content.video.repository.VideoRepository;
import com.yatharth.contentplatform.exception.InvalidOperationException;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@RequiredArgsConstructor
public class VideoQualityService {

    private final VideoRepository videoRepository;
    private final VideoQualityEngine videoQualityEngine;

    @Transactional
    public Video evaluate(Long videoId) {

        Video video = videoRepository.findById(videoId)
                .orElseThrow(() ->
                        new ResourceNotFoundException(
                                "Video not found: " + videoId
                        )
                );

        if (video.getStatus() != VideoStatus.ASSEMBLED) {
            throw new InvalidOperationException(
                    "Only assembled videos can be evaluated"
            );
        }

        video.setStatus(VideoStatus.QUALITY_CHECK);

        QualityEvaluationResult result =
                videoQualityEngine.evaluate(video);

        video.setQualityScore(result.qualityScore());
        video.setRiskScore(result.riskScore());

        if (result.approved()) {
            video.setStatus(VideoStatus.PUBLISH_READY);
        } else {
            video.setStatus(VideoStatus.REJECTED);
        }

        return videoRepository.save(video);
    }
}