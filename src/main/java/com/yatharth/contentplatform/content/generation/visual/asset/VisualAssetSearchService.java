package com.yatharth.contentplatform.content.generation.visual.asset;

import com.yatharth.contentplatform.content.generation.story.ProvidedImageAsset;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

@Slf4j
@Service
public class VisualAssetSearchService {

    private static final Duration CACHE_TTL =
            Duration.ofMinutes(30);

    private static final int MAX_CACHE_ENTRIES =
            1_000;

    private final List<VisualAssetProvider> providers;

    private final Map<SearchCacheKey, CachedSearchResult> searchCache =
            new ConcurrentHashMap<>();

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
                this.providers.stream()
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
        return searchCandidates(
                query,
                limit
        ).stream()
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

        int perProviderLimit =
                Math.max(
                        5,
                        safeLimit
                );

        Map<String, VisualAssetCandidate> unique =
                new LinkedHashMap<>();

        for (VisualAssetProvider provider :
                providers) {

            List<VisualAssetCandidate> results =
                    searchProviderCached(
                            provider,
                            query,
                            perProviderLimit
                    );

            for (VisualAssetCandidate candidate :
                    results) {

                if (!isUsable(
                        candidate
                )) {
                    continue;
                }

                /*
                 * The same upstream image may be indexed by more
                 * than one source/provider.
                 */
                unique.putIfAbsent(
                        candidate.url(),
                        candidate
                );
            }
        }

        List<VisualAssetCandidate> candidates =
                new ArrayList<>(
                        unique.values()
                );

        if (candidates.size()
                > safeLimit) {

            candidates =
                    new ArrayList<>(
                            candidates.subList(
                                    0,
                                    safeLimit
                            )
                    );
        }

        log.info(
                "[ASSET-SEARCH] query='{}', pooledCandidates={}",
                query,
                candidates.size()
        );

        return List.copyOf(
                candidates
        );
    }

    private List<VisualAssetCandidate> searchProviderCached(
            VisualAssetProvider provider,
            String query,
            int limit
    ) {
        String normalizedQuery =
                normalizeQuery(
                        query
                );

        SearchCacheKey cacheKey =
                new SearchCacheKey(
                        provider.sourceType(),
                        normalizedQuery,
                        limit
                );

        CachedSearchResult cached =
                searchCache.get(
                        cacheKey
                );

        if (cached != null
                && !cached.isExpired()) {

            log.info(
                    "[ASSET-SEARCH-CACHE] HIT provider={}, query='{}', results={}",
                    provider.sourceType(),
                    normalizedQuery,
                    cached.results()
                            .size()
            );

            return cached.results();
        }

        if (cached != null) {
            searchCache.remove(
                    cacheKey
            );
        }

        log.info(
                "[ASSET-SEARCH-CACHE] MISS provider={}, query='{}'",
                provider.sourceType(),
                normalizedQuery
        );

        List<VisualAssetCandidate> results;

        try {
            results =
                    provider.search(
                            normalizedQuery,
                            limit
                    );

        } catch (Exception exception) {

            log.warn(
                    "[ASSET-SEARCH] Provider {} failed for query='{}'. Continuing.",
                    provider.sourceType(),
                    normalizedQuery,
                    exception
            );

            results =
                    List.of();
        }

        List<VisualAssetCandidate> immutable =
                List.copyOf(
                        results
                );

        /*
         * Do not permanently hammer providers when they return no data,
         * but briefly cache the empty response too.
         *
         * This prevents 9 beats from repeating the same failing lookup.
         */
        Duration ttl =
                immutable.isEmpty()
                        ? Duration.ofMinutes(2)
                        : CACHE_TTL;

        putCacheEntry(
                cacheKey,
                new CachedSearchResult(
                        immutable,
                        Instant.now()
                                .plus(
                                        ttl
                                )
                )
        );

        log.info(
                "[ASSET-SEARCH] provider={} query='{}' returned={}",
                provider.sourceType(),
                normalizedQuery,
                immutable.size()
        );

        return immutable;
    }

    private void putCacheEntry(
            SearchCacheKey key,
            CachedSearchResult value
    ) {
        if (searchCache.size()
                >= MAX_CACHE_ENTRIES) {

            evictExpiredEntries();
        }

        /*
         * Simple bounded fallback for the prototype.
         * We will persist material search cache later.
         */
        if (searchCache.size()
                >= MAX_CACHE_ENTRIES) {

            SearchCacheKey firstKey =
                    searchCache.keySet()
                            .stream()
                            .findFirst()
                            .orElse(
                                    null
                            );

            if (firstKey != null) {
                searchCache.remove(
                        firstKey
                );
            }
        }

        searchCache.put(
                key,
                value
        );
    }

    private void evictExpiredEntries() {
        Instant now =
                Instant.now();

        searchCache.entrySet()
                .removeIf(
                        entry ->
                                !entry.getValue()
                                        .expiresAt()
                                        .isAfter(
                                                now
                                        )
                );
    }

    private String normalizeQuery(
            String query
    ) {
        return query.trim()
                .toLowerCase(
                        Locale.ROOT
                )
                .replaceAll(
                        "\\s+",
                        " "
                );
    }

    private boolean isUsable(
            VisualAssetCandidate candidate
    ) {
        return candidate != null
                && candidate.assetId() != null
                && !candidate.assetId()
                .isBlank()
                && candidate.url() != null
                && !candidate.url()
                .isBlank();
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

    private record SearchCacheKey(
            VisualAssetSourceType provider,
            String query,
            int limit
    ) {
    }

    private record CachedSearchResult(
            List<VisualAssetCandidate> results,
            Instant expiresAt
    ) {
        boolean isExpired() {
            return !Instant.now()
                    .isBefore(
                            expiresAt
                    );
        }
    }
}