package com.yatharth.contentplatform.source.anime.transcript;

import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptCacheService;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptSnapshot;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1/anime-source-content")
@RequiredArgsConstructor
public class AnimeDubTranscriptController {

    private final SourceContentRepository sourceContentRepository;
    private final AnimeDubTranscriptCacheService cacheService;

    @PostMapping("/{sourceContentId}/dub-transcript/cache")
    public AnimeDubTranscriptCacheResponse cacheDubTranscriptWindow(
            @PathVariable Long sourceContentId,
            @RequestParam("startTimeSeconds") double startTimeSeconds,
            @RequestParam("endTimeSeconds") double endTimeSeconds
    ) {
        SourceContent sourceContent = findSourceContent(sourceContentId);

        AnimeDubTranscriptSnapshot snapshot = cacheService.getOrCreateWindow(
                sourceContent,
                startTimeSeconds,
                endTimeSeconds
        );

        return new AnimeDubTranscriptCacheResponse(
                snapshot.sourceContentId(),
                snapshot.sourceFingerprint(),
                snapshot.configFingerprint(),
                snapshot.windowStartTimeSeconds(),
                snapshot.windowEndTimeSeconds(),
                snapshot.audioStreamIndex(),
                snapshot.language(),
                snapshot.engine(),
                snapshot.modelName(),
                snapshot.words().size()
        );
    }

    @PostMapping("/{sourceContentId}/dub-transcript/import")
    public AnimeDubTranscriptCacheResponse importFullEpisodeDubTranscript(
            @PathVariable Long sourceContentId,
            @RequestBody AnimeDubTranscriptImportRequest request
    ) {
        SourceContent sourceContent = findSourceContent(sourceContentId);

        AnimeDubTranscriptSnapshot snapshot =
                cacheService.importFullEpisode(
                        sourceContent,
                        request
                );

        return new AnimeDubTranscriptCacheResponse(
                snapshot.sourceContentId(),
                snapshot.sourceFingerprint(),
                snapshot.configFingerprint(),
                snapshot.windowStartTimeSeconds(),
                snapshot.windowEndTimeSeconds(),
                snapshot.audioStreamIndex(),
                snapshot.language(),
                snapshot.engine(),
                snapshot.modelName(),
                snapshot.words().size()
        );
    }

    @PostMapping("/{sourceContentId}/dub-transcript/preprocess")
    public AnimeDubTranscriptPreprocessResponse preprocessDubTranscript(
            @PathVariable Long sourceContentId,
            @RequestBody(required = false) AnimeDubTranscriptPreprocessRequest request
    ) {
        SourceContent sourceContent = findSourceContent(sourceContentId);
        AnimeDubTranscriptPreprocessRequest resolved = request == null
                ? new AnimeDubTranscriptPreprocessRequest(null, null)
                : request;

        long startedAtNanos = System.nanoTime();

        AnimeDubTranscriptCacheService.PreprocessResult result = cacheService.preprocessEpisode(
                sourceContent,
                resolved.resolvedChunkSeconds(),
                resolved.resolvedOverlapSeconds()
        );

        double elapsedSeconds =
                (System.nanoTime() - startedAtNanos)
                        / 1_000_000_000.0;

        AnimeDubTranscriptSnapshot transcript = result.transcript();

        double coverageStartTimeSeconds =
                transcript.windowStartTimeSeconds() == null
                        ? 0.0
                        : transcript.windowStartTimeSeconds();
        double coverageEndTimeSeconds =
                transcript.windowEndTimeSeconds() == null
                        ? result.episodeDurationSeconds()
                        : transcript.windowEndTimeSeconds();

        return new AnimeDubTranscriptPreprocessResponse(
                transcript.sourceContentId(),
                "READY",
                transcript.sourceFingerprint(),
                transcript.configFingerprint(),
                result.episodeDurationSeconds(),
                result.chunkSeconds(),
                result.overlapSeconds(),
                result.totalChunks(),
                coverageStartTimeSeconds,
                coverageEndTimeSeconds,
                transcript.words().size(),
                transcript.language(),
                transcript.engine(),
                transcript.modelName(),
                Math.round(elapsedSeconds * 1000.0) / 1000.0
        );
    }

    private SourceContent findSourceContent(Long sourceContentId) {
        return sourceContentRepository
                .findById(sourceContentId)
                .orElseThrow(() -> new ResourceNotFoundException(
                        "Source content not found with id: " + sourceContentId
                ));
    }
}