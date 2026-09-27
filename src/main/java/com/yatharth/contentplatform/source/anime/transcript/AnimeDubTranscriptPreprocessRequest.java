package com.yatharth.contentplatform.source.anime.transcript;

public record AnimeDubTranscriptPreprocessRequest(
        Double chunkSeconds,
        Double overlapSeconds
) {

    private static final double DEFAULT_CHUNK_SECONDS = 60.0;
    private static final double DEFAULT_OVERLAP_SECONDS = 6.0;

    public double resolvedChunkSeconds() {
        return chunkSeconds == null ? DEFAULT_CHUNK_SECONDS : chunkSeconds;
    }

    public double resolvedOverlapSeconds() {
        return overlapSeconds == null ? DEFAULT_OVERLAP_SECONDS : overlapSeconds;
    }
}