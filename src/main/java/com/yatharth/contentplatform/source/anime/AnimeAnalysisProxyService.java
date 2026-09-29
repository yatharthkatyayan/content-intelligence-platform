package com.yatharth.contentplatform.source.anime;

import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.anime.dto.AnimeAnalysisProxyResponse;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;

@Service
@RequiredArgsConstructor
@Slf4j
public class AnimeAnalysisProxyService {

    private static final String LOCAL_MEDIA_PREFIX = "local-media:///";

    private final SourceContentRepository sourceContentRepository;
    private final AnimeAnalysisProxyMediaClient mediaClient;

    @Transactional(readOnly = true)
    public AnimeAnalysisProxyResponse create(Long sourceContentId) {
        SourceContent sourceContent = sourceContentRepository.findById(sourceContentId)
                .orElseThrow(() -> new ResourceNotFoundException(
                        "Source content not found: " + sourceContentId
                ));

        String relativePath = relativePath(sourceContent.getUrl());
        log.info(
                "[ANIME-ANALYSIS-PROXY] Creating/reusing analysis proxy. sourceContentId={}, relativePath={}",
                sourceContentId,
                relativePath
        );

        AnimeAnalysisProxyMediaClient.AnalysisProxy proxy = mediaClient.create(
                relativePath
        );

        return new AnimeAnalysisProxyResponse(
                sourceContentId,
                sourceContent.getTitle(),
                proxy.sourceFingerprint(),
                proxy.proxyConfigFingerprint(),
                proxy.proxyFileName(),
                proxy.proxyPath(),
                proxy.durationSeconds(),
                proxy.width(),
                proxy.height(),
                proxy.sizeBytes(),
                proxy.reusedExisting()
        );
    }

    private String relativePath(String sourceUrl) {
        if (sourceUrl == null || !sourceUrl.startsWith(LOCAL_MEDIA_PREFIX)) {
            throw new IllegalStateException(
                    "Analysis proxy requires a local-media:/// source URL"
            );
        }

        String encodedPath = sourceUrl.substring(LOCAL_MEDIA_PREFIX.length());
        String decoded = URLDecoder.decode(
                encodedPath,
                StandardCharsets.UTF_8
        );
        if (decoded.isBlank()) {
            throw new IllegalStateException(
                    "Local anime source URL contains no relative path"
            );
        }
        return decoded;
    }
}

