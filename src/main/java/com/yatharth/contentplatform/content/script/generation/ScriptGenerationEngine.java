package com.yatharth.contentplatform.content.script.generation;

import com.yatharth.contentplatform.content.idea.entity.ContentIdea;

public interface ScriptGenerationEngine {

    ScriptGenerationResult generate(ContentIdea idea);
}