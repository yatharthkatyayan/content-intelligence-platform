package com.yatharth.contentplatform.content.generation.visual.asset;

import com.yatharth.contentplatform.content.generation.story.ProvidedImageAsset;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@Slf4j
@Service
public class VisualAssetSearchService {

    private final List<VisualAssetProvider> providers;

    public VisualAssetSearchService(
            List<VisualAssetProvider> providers
    ) {

        this.providers =
                providers.stream()
                        .sorted(
                                this::compareProviders
                        )
                        .toList();

        log.info(
                "[ASSET-SEARCH] Registered providers: {}",
                this.providers
                        .stream()
                        .map(
                                provider ->
                                        provider.sourceType()
                                                .name()
                        )
                        .toList()
        );
    }

    public List<ProvidedImageAsset> search(
            String query,
            int limit
    ) {

        List<VisualAssetCandidate> candidates =
                searchCandidates(
                        query,
                        limit
                );

        return candidates.stream()
                .map(
                        candidate ->
                                new ProvidedImageAsset(
                                        candidate.assetId(),
                                        candidate.url(),
                                        candidate.description()
                                )
                )
                .toList();
    }

    public List<VisualAssetCandidate> searchCandidates(
            String query,
            int limit
    ) {

        if (query == null
                || query.isBlank()) {

            return List.of();
        }

        int safeLimit =
                Math.max(
                        1,
                        limit
                );

        Map<String, VisualAssetCandidate> unique =
                new LinkedHashMap<>();

        for (VisualAssetProvider provider :
                providers) {

            int remaining =
                    safeLimit
                            - unique.size();

            if (remaining <= 0) {
                break;
            }

            log.info(
                    "[ASSET-SEARCH] Searching provider={} query='{}'",
                    provider.sourceType(),
                    query
            );

            List<VisualAssetCandidate> results;

            try {

                results =
                        provider.search(
                                query,
                                remaining
                        );

            } catch (Exception exception) {

                log.warn(
                        "[ASSET-SEARCH] Provider {} failed. Continuing with other providers.",
                        provider.sourceType(),
                        exception
                );

                continue;
            }

            for (VisualAssetCandidate candidate :
                    results) {

                if (candidate == null
                        || candidate.assetId() == null) {

                    continue;
                }

                unique.putIfAbsent(
                        candidate.assetId(),
                        candidate
                );

                if (unique.size()
                        >= safeLimit) {

                    break;
                }
            }

            log.info(
                    "[ASSET-SEARCH] Provider={} added candidates. total={}",
                    provider.sourceType(),
                    unique.size()
            );
        }

        return new ArrayList<>(
                unique.values()
        );
    }

    private int compareProviders(
            VisualAssetProvider left,
            VisualAssetProvider right
    ) {

        return Integer.compare(
                priority(
                        left.sourceType()
                ),
                priority(
                        right.sourceType()
                )
        );
    }

    private int priority(
            VisualAssetSourceType sourceType
    ) {

        return switch (sourceType) {

            case CURATED_GITHUB ->
                    10;

            case NASA ->
                    20;

            case WIKIMEDIA ->
                    30;

            case OPENVERSE ->
                    40;

            case PEXELS ->
                    50;

            case PIXABAY ->
                    60;

            case WEB_DISCOVERY ->
                    100;
        };
    }
}