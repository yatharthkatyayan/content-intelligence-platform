package com.yatharth.contentplatform.source.anime.intelligence;

import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.anime.LocalAnimeMediaClient;
import com.yatharth.contentplatform.source.anime.workflow.AnimeEpisodeWorkflowResponse;
import com.yatharth.contentplatform.source.anime.workflow.AnimeEpisodeWorkflowService;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;

@Service
@RequiredArgsConstructor
public class AnimeEpisodeIntelligenceHandoffService {

    private static final String LOCAL_MEDIA_PREFIX = "local-media:///";

    private final SourceContentRepository sourceContentRepository;
    private final LocalAnimeMediaClient localAnimeMediaClient;
    private final AnimeEpisodeIntelligenceService intelligenceService;
    private final AnimeEpisodeWorkflowService workflowService;

    public AnimeEpisodeWorkflowResponse submit(
            Long sourceContentId,
            AnimeEpisodeIntelligenceResult result
    ) {
        if (!intelligenceService.requiresExternalSubmission()) {
            throw new IllegalStateException(
                    "External Episode Intelligence submission is not enabled"
            );
        }

        workflowService.assertWaitingForEpisodeIntelligence(sourceContentId);

        SourceContent sourceContent = sourceContentRepository
                .findById(sourceContentId)
                .orElseThrow(() -> new ResourceNotFoundException(
                        "Source content not found: " + sourceContentId
                ));

        String relativePath = relativePath(sourceContent);
        LocalAnimeMediaClient.Inspection inspection =
                localAnimeMediaClient.inspect(relativePath);

        intelligenceService.importExternal(
                sourceContent,
                inspection.sourceFingerprint(),
                inspection.durationSeconds(),
                result
        );

        return workflowService.completeExternalEpisodeIntelligence(
                sourceContentId
        );
    }

    private String relativePath(SourceContent sourceContent) {
        String sourceUrl = sourceContent.getUrl();
        if (sourceUrl == null || !sourceUrl.startsWith(LOCAL_MEDIA_PREFIX)) {
            throw new IllegalArgumentException(
                    "External Episode Intelligence requires a local-media anime source"
            );
        }

        return URLDecoder.decode(
                sourceUrl.substring(LOCAL_MEDIA_PREFIX.length()),
                StandardCharsets.UTF_8
        ).replace('\\', '/');
    }
}

