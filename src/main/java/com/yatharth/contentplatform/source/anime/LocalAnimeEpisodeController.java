package com.yatharth.contentplatform.source.anime;

import com.yatharth.contentplatform.source.anime.dto.IngestLocalAnimeEpisodeRequest;
import com.yatharth.contentplatform.source.anime.dto.LocalAnimeEpisodeResponse;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1/anime-episodes")
@RequiredArgsConstructor
public class LocalAnimeEpisodeController {

    private final LocalAnimeEpisodeIngestionService ingestionService;

    @PostMapping("/ingest")
    @ResponseStatus(HttpStatus.CREATED)
    public LocalAnimeEpisodeResponse ingest(
            @Valid @RequestBody IngestLocalAnimeEpisodeRequest request
    ) {
        return ingestionService.ingest(request);
    }
}
