package com.yatharth.contentplatform.content.idea.generation;

public record GeneratedIdea(
        String title,
        String hook,
        String angle,
        String description,
        Double originalityScore,
        Double audienceFitScore,
        Double transformationScore
) {
}