package com.yatharth.contentplatform.content.idea.generation;

import com.yatharth.contentplatform.content.entity.ContentCandidate;
import com.yatharth.contentplatform.source.entity.SourceSegment;

import java.util.List;

public interface IdeaGenerationEngine {

    IdeaGenerationResult generate(
            ContentCandidate candidate,
            List<SourceSegment> sourceSegments,
            String niche
    );
}