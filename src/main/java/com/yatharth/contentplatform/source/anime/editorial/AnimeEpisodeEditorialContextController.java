package com.yatharth.contentplatform.source.anime.editorial;

import com.yatharth.contentplatform.source.anime.transcript.correction.AnimeDubTranscriptCorrectionResponse;
import com.yatharth.contentplatform.source.anime.transcript.correction.AnimeDubTranscriptCorrectionService;
import com.yatharth.contentplatform.source.anime.transcript.correction.AnimeDubTranscriptCorrectionSubmission;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1/anime-source-content")
@RequiredArgsConstructor
public class AnimeEpisodeEditorialContextController {

    private final AnimeEpisodeEditorialContextService editorialContextService;
    private final AnimeDubTranscriptCorrectionService correctionService;

    @GetMapping("/{sourceContentId}/editorial-context")
    public AnimeEpisodeEditorialContextResponse editorialContext(
            @PathVariable Long sourceContentId
    ) {
        return editorialContextService.get(sourceContentId);
    }

    @PostMapping("/{sourceContentId}/transcript-corrections")
    public AnimeDubTranscriptCorrectionResponse submitTranscriptCorrections(
            @PathVariable Long sourceContentId,
            @RequestBody AnimeDubTranscriptCorrectionSubmission submission
    ) {
        return correctionService.submit(
                sourceContentId,
                submission
        );
    }
}
