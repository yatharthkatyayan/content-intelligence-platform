package com.yatharth.contentplatform.source.anime.transcript.service;

import com.yatharth.contentplatform.content.moment.render.SourceDialogueWord;

import java.util.List;

public record AnimeDubTranscriptSnapshot(
        Long sourceContentId,
        String sourceFingerprint,
        String configFingerprint,
        Double windowStartTimeSeconds,
        Double windowEndTimeSeconds,
        Integer audioStreamIndex,
        String language,
        String engine,
        String modelName,
        String transcriptText,
        List<SourceDialogueWord> words
) {
}
