package com.yatharth.contentplatform.source.anime.transcript;

import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptCacheService;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptSnapshot;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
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
        SourceContent sourceContent = sourceContentRepository
                .findById(sourceContentId)
                .orElseThrow(() -> new ResourceNotFoundException(
                        "Source content not found with id: " + sourceContentId
                ));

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
}
