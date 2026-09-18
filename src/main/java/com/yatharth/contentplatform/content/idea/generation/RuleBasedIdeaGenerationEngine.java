package com.yatharth.contentplatform.content.idea.generation;

import com.yatharth.contentplatform.content.entity.ContentCandidate;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import org.springframework.stereotype.Component;

import java.util.List;

@Component
public class RuleBasedIdeaGenerationEngine
        implements IdeaGenerationEngine {

    @Override
    public IdeaGenerationResult generate(
            ContentCandidate candidate,
            List<SourceSegment> sourceSegments,
            String niche
    ){

        var sourceContent = candidate.getSourceContent();

        String title = sourceContent.getTitle();

        GeneratedIdea idea1 = new GeneratedIdea(
                "What " + title + " Really Means",
                "Everyone is talking about " + title
                        + ", but here's what actually matters.",
                "Explain the underlying technology and its practical "
                        + "impact for " + niche,
                "Create an original commentary-driven explanation "
                        + "of the topic.",
                75.0,
                candidate.getAudienceFitScore(),
                candidate.getTransformationPotentialScore()
        );

        GeneratedIdea idea2 = new GeneratedIdea(
                "The Problem Behind " + title,
                "There's a bigger problem hiding behind this AI story.",
                "Focus on the problem, trade-offs, and limitations "
                        + "behind the technology.",
                "Create a critical analysis rather than summarizing "
                        + "the original source.",
                80.0,
                candidate.getAudienceFitScore(),
                85.0
        );

        GeneratedIdea idea3 = new GeneratedIdea(
                "What This Means for Developers",
                "If you're a developer, this trend could change "
                        + "how you work.",
                "Translate the technology into practical consequences "
                        + "for software developers.",
                "Create a developer-focused interpretation with "
                        + "examples and practical context.",
                85.0,
                90.0,
                90.0
        );

        return new IdeaGenerationResult(
                List.of(idea1, idea2, idea3)
        );
    }
}