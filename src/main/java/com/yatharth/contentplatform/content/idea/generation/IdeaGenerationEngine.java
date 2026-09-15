package com.yatharth.contentplatform.content.idea.generation;

import com.yatharth.contentplatform.content.entity.ContentCandidate;

public interface IdeaGenerationEngine {

    IdeaGenerationResult generate(
            ContentCandidate candidate,
            String niche
    );
}