package com.yatharth.contentplatform.content.anime.recap;

import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

/** Separate multi-part recap blueprint API; existing Highlight endpoints remain unchanged. */
@RestController
@RequiredArgsConstructor
@RequestMapping("/api/v1/anime-source-content/{sourceContentId}/recap-series")
public class EpisodeRecapSeriesController {
    private final EpisodeRecapSeriesService service;

    @PostMapping
    public ResponseEntity<EpisodeRecapSeriesResponse> register(
            @PathVariable Long sourceContentId,
            @RequestBody EpisodeRecapSeriesSubmission submission
    ) {
        return ResponseEntity.status(HttpStatus.CREATED)
                .body(service.register(sourceContentId, submission));
    }

    @GetMapping("/{revision}")
    public EpisodeRecapSeriesResponse get(
            @PathVariable Long sourceContentId,
            @PathVariable String revision
    ) {
        return service.get(sourceContentId, revision);
    }
}
