package com.yatharth.contentplatform.content.generation.visual.quality;

import com.yatharth.contentplatform.content.generation.script.NarrationScript;
import com.yatharth.contentplatform.content.generation.story.StoryBrief;

import java.util.List;
import java.util.Map;

public interface VisualAssetQualityEvaluator {

    Map<String, VisualAssetEvaluation> evaluate(
            StoryBrief storyBrief,
            NarrationScript narrationScript,
            List<VisualAssetReviewInput> assets
    );
}
