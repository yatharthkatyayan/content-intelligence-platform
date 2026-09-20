package com.yatharth.contentplatform.content.script.generation;

import com.yatharth.contentplatform.content.idea.entity.ContentIdea;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceSegment;

import java.util.List;

public interface ScriptGenerationEngine {

    ScriptGenerationResult generate(
            ContentIdea idea,
            SourceContent sourceContent,
            List<SourceSegment> sourceSegments
    );
}