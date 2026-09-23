package com.yatharth.contentplatform.content.generation.visual.asset;

import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Repository;

import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.time.Instant;
import java.util.List;
import java.util.Optional;

@Slf4j
@Repository
public class GitHubCuratedAssetRepository
        implements CuratedAssetRepository {

    private static final Duration REQUEST_TIMEOUT =
            Duration.ofSeconds(15);

    private static final Duration CACHE_DURATION =
            Duration.ofMinutes(5);

    private final ObjectMapper objectMapper;

    private final HttpClient httpClient;

    private final String metadataUrl;

    private volatile List<VisualAsset> cachedAssets =
            List.of();

    private volatile Instant cacheExpiresAt =
            Instant.EPOCH;

    public GitHubCuratedAssetRepository(
            ObjectMapper objectMapper,
            @Value("${content.visual-assets.metadata-url}")
            String metadataUrl
    ) {

        this.objectMapper =
                objectMapper;

        this.metadataUrl =
                metadataUrl;

        this.httpClient =
                HttpClient.newBuilder()
                        .connectTimeout(
                                Duration.ofSeconds(10)
                        )
                        .build();
    }

    @Override
    public List<VisualAsset> findAllApproved() {

        ensureLoaded();

        return cachedAssets.stream()
                .filter(
                        VisualAsset::approved
                )
                .filter(
                        this::isUsableLicense
                )
                .toList();
    }

    @Override
    public Optional<VisualAsset> findByAssetId(
            String assetId
    ) {

        if (assetId == null
                || assetId.isBlank()) {

            return Optional.empty();
        }

        ensureLoaded();

        return cachedAssets.stream()
                .filter(
                        asset ->
                                assetId.equals(
                                        asset.assetId()
                                )
                )
                .filter(
                        VisualAsset::approved
                )
                .filter(
                        this::isUsableLicense
                )
                .findFirst();
    }

    @Override
    public synchronized void refresh() {

        log.info(
                "[ASSET-LIBRARY] Refreshing curated visual assets from {}",
                metadataUrl
        );

        HttpRequest request =
                HttpRequest.newBuilder()
                        .uri(
                                URI.create(
                                        metadataUrl
                                )
                        )
                        .timeout(
                                REQUEST_TIMEOUT
                        )
                        .header(
                                "Accept",
                                "application/json"
                        )
                        .GET()
                        .build();

        try {

            HttpResponse<String> response =
                    httpClient.send(
                            request,
                            HttpResponse.BodyHandlers
                                    .ofString()
                    );

            if (response.statusCode() < 200
                    || response.statusCode() >= 300) {

                throw new IllegalStateException(
                        "Failed to load curated asset metadata. HTTP "
                                + response.statusCode()
                );
            }

            List<VisualAsset> assets =
                    objectMapper.readValue(
                            response.body(),
                            new TypeReference<List<VisualAsset>>() {
                            }
                    );

            cachedAssets =
                    assets == null
                            ? List.of()
                            : List.copyOf(
                            assets
                    );

            cacheExpiresAt =
                    Instant.now()
                            .plus(
                                    CACHE_DURATION
                            );

            long approvedCount =
                    cachedAssets.stream()
                            .filter(
                                    VisualAsset::approved
                            )
                            .count();

            log.info(
                    "[ASSET-LIBRARY] Loaded {} assets. approved={}",
                    cachedAssets.size(),
                    approvedCount
            );

        } catch (IOException exception) {

            log.error(
                    "[ASSET-LIBRARY] Failed reading curated asset library",
                    exception
            );

            throw new IllegalStateException(
                    "Failed to read curated asset library",
                    exception
            );

        } catch (InterruptedException exception) {

            Thread.currentThread()
                    .interrupt();

            throw new IllegalStateException(
                    "Curated asset library request interrupted",
                    exception
            );
        }
    }

    private void ensureLoaded() {

        if (!cachedAssets.isEmpty()
                && Instant.now()
                .isBefore(
                        cacheExpiresAt
                )) {

            return;
        }

        refresh();
    }

    private boolean isUsableLicense(
            VisualAsset asset
    ) {

        if (asset.licenseType() == null) {
            return false;
        }

        return switch (asset.licenseType()) {

            case PUBLIC_DOMAIN,
                 PERMISSIVE_LICENSE,
                 GENERATED_BY_US ->
                    true;

            /*
             * We deliberately do not automatically select
             * attribution-required assets until publication
             * supports attribution metadata.
             */
            case ATTRIBUTION_REQUIRED,
                 USER_PROVIDED,
                 UNKNOWN,
                 REJECTED ->
                    false;
        };
    }
}