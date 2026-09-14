package com.yatharth.contentplatform.content.idea.generation;

import com.yatharth.contentplatform.content.entity.ContentCandidate;
import org.springframework.stereotype.Component;

@Component
public class RuleBasedIdeaGenerationEngine
        implements IdeaGenerationEngine {

    @Override
    public GeneratedIdea generate(
            ContentCandidate candidate,
            String niche
    ) {

        var sourceContent = candidate.getSourceContent();

        String title =
                "What " + sourceContent.getTitle() + " Really Means";

        String hook =
                "Everyone is talking about "
                        + sourceContent.getTitle()
                        + ", but here's what actually matters.";

        String angle =
                "Explain the underlying technology and its practical "
                        + "impact for "
                        + niche;

        String description =
                "Create an original commentary-driven video that "
                        + "explains the topic in a new context rather "
                        + "than reproducing the source content.";

        return new GeneratedIdea(
                title,
                hook,
                angle,
                description,
                75.0,
                candidate.getAudienceFitScore(),
                candidate.getTransformationPotentialScore()
        );
    }
}