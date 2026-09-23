package com.yatharth.contentplatform.content.generation.visual.asset.openverse;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.content.generation.visual.asset.VisualAssetCandidate;
import com.yatharth.contentplatform.content.generation.visual.asset.VisualAssetLicenseType;
import com.yatharth.contentplatform.content.generation.visual.asset.VisualAssetProvider;
import com.yatharth.contentplatform.content.generation.visual.asset.VisualAssetSourceType;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

import java.io.IOException;
import java.net.URI;
import java.net.URLEncoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Objects;

@Slf4j
@Component
public class OpenverseAssetProvider
        implements VisualAssetProvider {

    private static final Duration REQUEST_TIMEOUT =
            Duration.ofSeconds(20);

    private final ObjectMapper objectMapper;

    private final HttpClient httpClient;

    private final String baseUrl;

    private final boolean enabled;

    public OpenverseAssetProvider(
            ObjectMapper objectMapper,
            @Value("${content.visual-assets.openverse.base-url:https://api.openverse.org/v1}")
            String baseUrl,
            @Value("${content.visual-assets.openverse.enabled:true}")
            boolean enabled
    ) {

        this.objectMapper =
                objectMapper;

        this.baseUrl =
                baseUrl;

        this.enabled =
                enabled;

        this.httpClient =
                HttpClient.newBuilder()
                        .connectTimeout(
                                Duration.ofSeconds(10)
                        )
                        .build();
    }

    @Override
    public List<VisualAssetCandidate> search(
            String query,
            int limit
    ) {

        if (!enabled) {

            return List.of();
        }

        if (query == null
                || query.isBlank()) {

            return List.of();
        }

        int safeLimit =
                Math.max(
                        1,
                        Math.min(
                                limit,
                                20
                        )
                );

        String encodedQuery =
                URLEncoder.encode(
                        query,
                        StandardCharsets.UTF_8
                );

        String url =
                baseUrl
                        + "/images/"
                        + "?q="
                        + encodedQuery
                        + "&page_size="
                        + safeLimit;

        log.info(
                "[OPENVERSE] Searching query='{}', limit={}",
                query,
                safeLimit
        );

        HttpRequest request =
                HttpRequest.newBuilder()
                        .uri(
                                URI.create(
                                        url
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

                log.warn(
                        "[OPENVERSE] Search failed. status={}",
                        response.statusCode()
                );

                return List.of();
            }

            OpenverseImageSearchResponse searchResponse =
                    objectMapper.readValue(
                            response.body(),
                            OpenverseImageSearchResponse.class
                    );

            if (searchResponse.results() == null) {

                return List.of();
            }

            List<VisualAssetCandidate> candidates =
                    searchResponse.results()
                            .stream()
                            .map(
                                    this::toCandidate
                            )
                            .filter(
                                    Objects::nonNull
                            )
                            .filter(
                                    this::isAutomaticallyUsable
                            )
                            .toList();

            log.info(
                    "[OPENVERSE] query='{}', returned={}, automaticallyUsable={}",
                    query,
                    searchResponse.results()
                            .size(),
                    candidates.size()
            );

            return candidates;

        } catch (IOException exception) {

            log.warn(
                    "[OPENVERSE] Search failed due to IO error",
                    exception
            );

            return List.of();

        } catch (InterruptedException exception) {

            Thread.currentThread()
                    .interrupt();

            throw new IllegalStateException(
                    "Openverse request interrupted",
                    exception
            );
        }
    }

    @Override
    public VisualAssetSourceType sourceType() {

        return VisualAssetSourceType.OPENVERSE;
    }

    private VisualAssetCandidate toCandidate(
            OpenverseImageResult result
    ) {

        if (result.id() == null
                || result.url() == null
                || result.url().isBlank()) {

            return null;
        }

        VisualAssetLicenseType licenseType =
                mapLicense(
                        result.license()
                );

        String description =
                buildDescription(
                        result
                );

        List<String> tags =
                extractTags(
                        result.tags()
                );

        return new VisualAssetCandidate(
                "openverse-"
                        + result.id(),
                result.url(),
                result.thumbnail(),
                description,
                tags,
                List.of(),
                result.foreign_landing_url(),
                firstNonBlank(
                        result.provider(),
                        result.source(),
                        "Openverse"
                ),
                result.creator(),
                licenseType,
                result.license(),
                result.license_url(),
                licenseType
                        == VisualAssetLicenseType.ATTRIBUTION_REQUIRED,
                VisualAssetSourceType.OPENVERSE
        );
    }

    private VisualAssetLicenseType mapLicense(
            String license
    ) {

        if (license == null) {

            return VisualAssetLicenseType.UNKNOWN;
        }

        String normalized =
                license
                        .trim()
                        .toLowerCase(
                                Locale.ROOT
                        );

        return switch (normalized) {

            case "cc0",
                 "pdm",
                 "publicdomain",
                 "public-domain" ->
                    VisualAssetLicenseType.PUBLIC_DOMAIN;

            case "by",
                 "cc-by",
                 "by-sa",
                 "cc-by-sa" ->
                    VisualAssetLicenseType.ATTRIBUTION_REQUIRED;

            default ->
                    VisualAssetLicenseType.UNKNOWN;
        };
    }

    private boolean isAutomaticallyUsable(
            VisualAssetCandidate candidate
    ) {

        /*
         * First automated release is deliberately conservative.
         *
         * Attribution handling will be added separately.
         */
        return candidate.licenseType()
                == VisualAssetLicenseType.PUBLIC_DOMAIN;
    }

    private String buildDescription(
            OpenverseImageResult result
    ) {

        List<String> parts =
                new ArrayList<>();

        if (result.title() != null
                && !result.title().isBlank()) {

            parts.add(
                    result.title()
            );
        }

        List<String> tags =
                extractTags(
                        result.tags()
                );

        if (!tags.isEmpty()) {

            parts.add(
                    String.join(
                            ", ",
                            tags
                    )
            );
        }

        if (parts.isEmpty()) {

            return "Openverse image";
        }

        return String.join(
                " - ",
                parts
        );
    }

    private List<String> extractTags(
            List<Map<String, Object>> rawTags
    ) {

        if (rawTags == null
                || rawTags.isEmpty()) {

            return List.of();
        }

        return rawTags.stream()
                .map(
                        tag ->
                                tag.get(
                                        "name"
                                )
                )
                .filter(
                        Objects::nonNull
                )
                .map(
                        Object::toString
                )
                .filter(
                        value ->
                                !value.isBlank()
                )
                .distinct()
                .limit(
                        15
                )
                .toList();
    }

    private String firstNonBlank(
            String... values
    ) {

        for (String value :
                values) {

            if (value != null
                    && !value.isBlank()) {

                return value;
            }
        }

        return null;
    }
}