package com.yatharth.contentplatform.source.anime.intelligence;

import java.util.List;

public record AnimeEpisodeIntelligenceResult(
        String episodeSummary,
        List<StoryBeat> storyBeats,
        List<CandidateStory> candidateStories,
        List<ProtectedMoment> protectedMoments
) {

    public record StoryBeat(
            double startTimeSeconds,
            double endTimeSeconds,
            String type,
            String summary,
            double importanceScore
    ) {
    }

    public record CandidateStory(
            String title,
            double startTimeSeconds,
            double endTimeSeconds,
            String storySummary,
            String hookPotential,
            double candidateScore,
            List<SourceAnchor> sourceAnchors
    ) {
    }

    public record SourceAnchor(
            double startTimeSeconds,
            double endTimeSeconds,
            String role,
            String description,
            boolean preserveSourceAudio,
            boolean mustExperience
    ) {
    }

    public record ProtectedMoment(
            double startTimeSeconds,
            double endTimeSeconds,
            String type,
            String description,
            boolean preserveSourceAudio
    ) {
    }
}
