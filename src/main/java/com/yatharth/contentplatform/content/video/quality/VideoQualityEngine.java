package com.yatharth.contentplatform.content.video.quality;

import com.yatharth.contentplatform.content.video.entity.Video;

public interface VideoQualityEngine {

    QualityEvaluationResult evaluate(Video video);
}