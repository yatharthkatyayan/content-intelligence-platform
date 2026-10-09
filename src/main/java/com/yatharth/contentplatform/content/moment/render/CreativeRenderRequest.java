package com.yatharth.contentplatform.content.moment.render;

import com.yatharth.contentplatform.content.moment.creative.CreativeScene;
import com.fasterxml.jackson.annotation.JsonInclude;

import java.util.List;

public record CreativeRenderRequest(
        String sourceUrl,
        List<CreativeScene> scenes,
        String outputName,
        String imageFramingPolicy,
        String videoFramingPolicy,
        String outputFrameRate,
        Double narrationPlaybackRate,
        List<SourceDialogueWord> sourceDialogueWords,
        List<VideoShotEdit> videoShotEdits,
        @JsonInclude(JsonInclude.Include.NON_NULL)
        List<SourceVideoReactionInsert> videoReactionInserts,
        @JsonInclude(JsonInclude.Include.NON_NULL)
        String pictureGrade,
        @JsonInclude(JsonInclude.Include.NON_NULL)
        String renderProfile
) {
    /** Previous Step17D canonical constructor; legacy JSON remains unchanged. */
    public CreativeRenderRequest(
            String sourceUrl, List<CreativeScene> scenes, String outputName,
            String imageFramingPolicy, String videoFramingPolicy,
            String outputFrameRate, Double narrationPlaybackRate,
            List<SourceDialogueWord> sourceDialogueWords,
            List<VideoShotEdit> videoShotEdits,
            List<SourceVideoReactionInsert> videoReactionInserts
    ) {
        this(sourceUrl, scenes, outputName, imageFramingPolicy,
                videoFramingPolicy, outputFrameRate, narrationPlaybackRate,
                sourceDialogueWords, videoShotEdits, videoReactionInserts, null, null);
    }

    // Existing callers and older persisted jobs do not carry this optional
    // visual-only edit; preserve their original render contract.
    public CreativeRenderRequest(
            String sourceUrl, List<CreativeScene> scenes, String outputName,
            String imageFramingPolicy, String videoFramingPolicy,
            String outputFrameRate, Double narrationPlaybackRate,
            List<SourceDialogueWord> sourceDialogueWords,
            List<VideoShotEdit> videoShotEdits
    ) {
        this(sourceUrl, scenes, outputName, imageFramingPolicy,
                videoFramingPolicy, outputFrameRate, narrationPlaybackRate,
                sourceDialogueWords, videoShotEdits, null);
    }

    public CreativeRenderRequest(
            String sourceUrl,
            List<CreativeScene> scenes,
            String outputName,
            String imageFramingPolicy,
            String videoFramingPolicy,
            String outputFrameRate,
            Double narrationPlaybackRate,
            List<SourceDialogueWord> sourceDialogueWords
    ) {
        this(sourceUrl, scenes, outputName, imageFramingPolicy, videoFramingPolicy,
                outputFrameRate, narrationPlaybackRate, sourceDialogueWords, null);
    }

    public CreativeRenderRequest(String sourceUrl, List<CreativeScene> scenes, String outputName,
                                 String imageFramingPolicy, String videoFramingPolicy,
                                 String outputFrameRate, Double narrationPlaybackRate) {
        this(sourceUrl, scenes, outputName, imageFramingPolicy, videoFramingPolicy,
                outputFrameRate, narrationPlaybackRate, null, null);
    }

    public CreativeRenderRequest(String sourceUrl, List<CreativeScene> scenes, String outputName,
                                 String imageFramingPolicy, String videoFramingPolicy,
                                 String outputFrameRate) {
        this(sourceUrl, scenes, outputName, imageFramingPolicy, videoFramingPolicy,
                outputFrameRate, 1.0, null, null);
    }

    public CreativeRenderRequest(String sourceUrl, List<CreativeScene> scenes, String outputName) {
        this(sourceUrl, scenes, outputName, "FIT_BLUR", "FIT_BLUR", "30", 1.0, null, null);
    }

    public CreativeRenderRequest(String sourceUrl, List<CreativeScene> scenes, String outputName,
                                 String imageFramingPolicy) {
        this(sourceUrl, scenes, outputName, imageFramingPolicy, "FIT_BLUR", "30", 1.0, null, null);
    }
}
