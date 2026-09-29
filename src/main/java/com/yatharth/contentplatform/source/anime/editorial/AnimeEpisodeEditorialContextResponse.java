package com.yatharth.contentplatform.source.anime.editorial;

import com.yatharth.contentplatform.content.moment.render.VideoShotEdit;

import java.util.List;

public record AnimeEpisodeEditorialContextResponse(
        String contextVersion,
        String contextFingerprint,
        Long sourceContentId,
        String title,
        String description,
        String sourceUrl,
        String sourceFingerprint,
        String transcriptionConfigFingerprint,
        double episodeDurationSeconds,
        Transcript transcript,
        VideoAnalysis videoAnalysis
) {

    public record Transcript(
            String language,
            String engine,
            String modelName,
            int wordCount,
            String effectiveText,
            List<Word> words
    ) {
    }

    public record Word(
            int wordIndex,
            String originalText,
            String effectiveText,
            double startTimeSeconds,
            double endTimeSeconds,
            Double whisperConfidence,
            boolean corrected,
            Double correctionConfidence,
            String correctionReason,
            String correctionModel
    ) {
    }

    public record VideoAnalysis(
            String analysisVersion,
            int chunkSeconds,
            int editCount,
            List<VideoShotEdit> edits
    ) {
    }
}
