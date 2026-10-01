package com.yatharth.contentplatform.source.anime;

import com.yatharth.contentplatform.source.anime.dto.AnimeAnalysisProxyResponse;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1/anime-source-content")
@RequiredArgsConstructor
public class AnimeAnalysisProxyController {

    private final AnimeAnalysisProxyService analysisProxyService;

    @PostMapping("/{sourceContentId}/analysis-proxy")
    public AnimeAnalysisProxyResponse create(
            @PathVariable Long sourceContentId
    ) {
        return analysisProxyService.create(sourceContentId);
    }
}

