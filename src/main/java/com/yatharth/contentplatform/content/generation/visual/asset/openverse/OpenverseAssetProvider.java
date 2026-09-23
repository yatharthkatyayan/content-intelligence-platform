package com.yatharth.contentplatform.content.generation.visual.asset.openverse;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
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
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Objects;

@Slf4j
@Component
public class OpenverseAssetProvider implements VisualAssetProvider {

    private static final Duration CONNECT_TIMEOUT =
            Duration.ofSeconds(10);

    private static final Duration REQUEST_TIMEOUT =
            Duration.ofSeconds(20);

    private static final int MAX_REQUEST_RESULTS =
            50;

    private static final int MAX_SEARCH_ATTEMPTS =
            3;

    private static final long DEFAULT_RATE_LIMIT_BACKOFF_MS =
            1_500L;

    /*
     * Refresh a little before the actual expiry.
     */
    private static final Duration TOKEN_REFRESH_MARGIN =
            Duration.ofSeconds(30);

    private final ObjectMapper objectMapper;
    private final HttpClient httpClient;

    private final String baseUrl;
    private final String clientId;
    private final String clientSecret;
    private final boolean enabled;

    private volatile String accessToken;
    private volatile Instant accessTokenExpiresAt =
            Instant.EPOCH;

    public OpenverseAssetProvider(
            ObjectMapper objectMapper,
            @Value("${content.visual-assets.openverse.base-url:https://api.openverse.org/v1}")
            String baseUrl,
            @Value("${content.visual-assets.openverse.client-id:}")
            String clientId,
            @Value("${content.visual-assets.openverse.client-secret:}")
            String clientSecret,
            @Value("${content.visual-assets.openverse.enabled:true}")
            boolean enabled
    ) {
        this.objectMapper = objectMapper;

        this.baseUrl =
                stripTrailingSlash(baseUrl);

        this.clientId =
                clientId == null
                        ? ""
                        : clientId.trim();

        this.clientSecret =
                clientSecret == null
                        ? ""
                        : clientSecret.trim();

        this.enabled = enabled;

        this.httpClient =
                HttpClient.newBuilder()
                        .connectTimeout(CONNECT_TIMEOUT)
                        .build();
    }

    @Override
    public List<VisualAssetCandidate> search(
            String query,
            int limit
    ) {
        if (!enabled
                || query == null
                || query.isBlank()) {

            return List.of();
        }

        if (!hasCredentials()) {
            log.error(
                    "[OPENVERSE] Provider enabled but OAuth credentials are missing. "
                            + "Set OPENVERSE_CLIENT_ID and OPENVERSE_CLIENT_SECRET."
            );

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

        int requestSize =
                Math.min(
                        MAX_REQUEST_RESULTS,
                        Math.max(
                                20,
                                safeLimit * 5
                        )
                );

        String encodedQuery =
                URLEncoder.encode(
                        query,
                        StandardCharsets.UTF_8
                );

        String searchUrl =
                baseUrl
                        + "/images/"
                        + "?q="
                        + encodedQuery
                        + "&page_size="
                        + requestSize;

        for (int attempt = 1;
             attempt <= MAX_SEARCH_ATTEMPTS;
             attempt++) {

            String token =
                    getAccessToken();

            HttpRequest request =
                    HttpRequest.newBuilder()
                            .uri(
                                    URI.create(
                                            searchUrl
                                    )
                            )
                            .timeout(
                                    REQUEST_TIMEOUT
                            )
                            .header(
                                    "Accept",
                                    "application/json"
                            )
                            .header(
                                    "Authorization",
                                    "Bearer " + token
                            )
                            .GET()
                            .build();

            log.info(
                    "[OPENVERSE] Searching query='{}', desired={}, requestSize={}, attempt={}/{}",
                    query,
                    safeLimit,
                    requestSize,
                    attempt,
                    MAX_SEARCH_ATTEMPTS
            );

            HttpResponse<String> response;

            try {
                response =
                        httpClient.send(
                                request,
                                HttpResponse.BodyHandlers
                                        .ofString()
                        );

            } catch (IOException exception) {

                log.warn(
                        "[OPENVERSE] IO failure. query='{}', attempt={}/{}",
                        query,
                        attempt,
                        MAX_SEARCH_ATTEMPTS,
                        exception
                );

                if (attempt
                        == MAX_SEARCH_ATTEMPTS) {

                    return List.of();
                }

                sleep(
                        DEFAULT_RATE_LIMIT_BACKOFF_MS
                                * attempt
                );

                continue;

            } catch (InterruptedException exception) {

                Thread.currentThread()
                        .interrupt();

                throw new IllegalStateException(
                        "Openverse request interrupted",
                        exception
                );
            }

            int status =
                    response.statusCode();

            if (status >= 200
                    && status < 300) {

                return parseCandidates(
                        query,
                        safeLimit,
                        response.body()
                );
            }

            /*
             * A stale/invalid token should not poison subsequent requests.
             */
            if (status == 401) {

                log.warn(
                        "[OPENVERSE] Authentication rejected. Clearing cached token. query='{}'",
                        query
                );

                invalidateToken();

                if (attempt
                        == MAX_SEARCH_ATTEMPTS) {

                    return List.of();
                }

                continue;
            }

            if (status == 429) {

                long delayMs =
                        resolveRetryDelayMs(
                                response,
                                attempt
                        );

                log.warn(
                        "[OPENVERSE] Rate limited. query='{}', retryInMs={}, attempt={}/{}",
                        query,
                        delayMs,
                        attempt,
                        MAX_SEARCH_ATTEMPTS
                );

                if (attempt
                        == MAX_SEARCH_ATTEMPTS) {

                    return List.of();
                }

                sleep(
                        delayMs
                );

                continue;
            }

            if (status >= 500) {

                log.warn(
                        "[OPENVERSE] Server error. status={}, query='{}', attempt={}/{}",
                        status,
                        query,
                        attempt,
                        MAX_SEARCH_ATTEMPTS
                );

                if (attempt
                        == MAX_SEARCH_ATTEMPTS) {

                    return List.of();
                }

                sleep(
                        DEFAULT_RATE_LIMIT_BACKOFF_MS
                                * attempt
                );

                continue;
            }

            log.warn(
                    "[OPENVERSE] Search rejected. status={}, query='{}', response={}",
                    status,
                    query,
                    truncate(
                            response.body(),
                            500
                    )
            );

            return List.of();
        }

        return List.of();
    }

    @Override
    public VisualAssetSourceType sourceType() {
        return VisualAssetSourceType.OPENVERSE;
    }

    private List<VisualAssetCandidate> parseCandidates(
            String query,
            int safeLimit,
            String body
    ) {
        try {
            OpenverseImageSearchResponse searchResponse =
                    objectMapper.readValue(
                            body,
                            OpenverseImageSearchResponse.class
                    );

            if (searchResponse.results() == null
                    || searchResponse.results().isEmpty()) {

                log.info(
                        "[OPENVERSE] query='{}', rawResults=0",
                        query
                );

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
                            .limit(
                                    safeLimit
                            )
                            .toList();

            log.info(
                    "[OPENVERSE] query='{}', rawResults={}, automaticallyUsable={}",
                    query,
                    searchResponse.results()
                            .size(),
                    candidates.size()
            );

            return candidates;

        } catch (Exception exception) {

            log.warn(
                    "[OPENVERSE] Failed parsing response. query='{}'",
                    query,
                    exception
            );

            return List.of();
        }
    }

    private String getAccessToken() {
        String currentToken =
                accessToken;

        Instant currentExpiry =
                accessTokenExpiresAt;

        if (currentToken != null
                && !currentToken.isBlank()
                && Instant.now()
                .plus(TOKEN_REFRESH_MARGIN)
                .isBefore(currentExpiry)) {

            return currentToken;
        }

        synchronized (this) {

            currentToken =
                    accessToken;

            currentExpiry =
                    accessTokenExpiresAt;

            if (currentToken != null
                    && !currentToken.isBlank()
                    && Instant.now()
                    .plus(TOKEN_REFRESH_MARGIN)
                    .isBefore(currentExpiry)) {

                return currentToken;
            }

            return requestNewAccessToken();
        }
    }

    private String requestNewAccessToken() {
        if (!hasCredentials()) {
            throw new IllegalStateException(
                    "Openverse OAuth credentials are missing"
            );
        }

        String tokenUrl =
                baseUrl
                        + "/auth_tokens/token/";

        String formBody =
                "grant_type=client_credentials"
                        + "&client_id="
                        + encodeFormValue(
                        clientId
                )
                        + "&client_secret="
                        + encodeFormValue(
                        clientSecret
                );

        HttpRequest request =
                HttpRequest.newBuilder()
                        .uri(
                                URI.create(
                                        tokenUrl
                                )
                        )
                        .timeout(
                                REQUEST_TIMEOUT
                        )
                        .header(
                                "Accept",
                                "application/json"
                        )
                        .header(
                                "Content-Type",
                                "application/x-www-form-urlencoded"
                        )
                        .POST(
                                HttpRequest.BodyPublishers
                                        .ofString(
                                                formBody
                                        )
                        )
                        .build();

        log.info(
                "[OPENVERSE] Requesting OAuth access token."
        );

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
                        "Openverse OAuth token request failed. HTTP "
                                + response.statusCode()
                                + ", response="
                                + truncate(
                                response.body(),
                                500
                        )
                );
            }

            OpenverseTokenResponse tokenResponse =
                    objectMapper.readValue(
                            response.body(),
                            OpenverseTokenResponse.class
                    );

            if (tokenResponse.accessToken() == null
                    || tokenResponse.accessToken().isBlank()) {

                throw new IllegalStateException(
                        "Openverse token response did not contain an access token"
                );
            }

            long expiresIn =
                    tokenResponse.expiresIn() != null
                            ? tokenResponse.expiresIn()
                            : 3_600L;

            accessToken =
                    tokenResponse.accessToken();

            accessTokenExpiresAt =
                    Instant.now()
                            .plusSeconds(
                                    Math.max(
                                            60,
                                            expiresIn
                                    )
                            );

            log.info(
                    "[OPENVERSE] OAuth token acquired. expiresInSeconds={}",
                    expiresIn
            );

            return accessToken;

        } catch (IOException exception) {

            throw new IllegalStateException(
                    "Failed requesting Openverse OAuth token",
                    exception
            );

        } catch (InterruptedException exception) {

            Thread.currentThread()
                    .interrupt();

            throw new IllegalStateException(
                    "Openverse OAuth request interrupted",
                    exception
            );
        }
    }

    private void invalidateToken() {
        synchronized (this) {
            accessToken = null;
            accessTokenExpiresAt =
                    Instant.EPOCH;
        }
    }

    private long resolveRetryDelayMs(
            HttpResponse<?> response,
            int attempt
    ) {
        String retryAfter =
                response.headers()
                        .firstValue(
                                "Retry-After"
                        )
                        .orElse(
                                null
                        );

        if (retryAfter != null) {
            try {
                long seconds =
                        Long.parseLong(
                                retryAfter.trim()
                        );

                return Math.max(
                        1_000L,
                        seconds * 1_000L
                );

            } catch (NumberFormatException ignored) {
                // Fall through to deterministic backoff.
            }
        }

        return DEFAULT_RATE_LIMIT_BACKOFF_MS
                * attempt;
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

        return new VisualAssetCandidate(
                "openverse-"
                        + result.id(),
                result.url(),
                result.thumbnail(),
                buildDescription(
                        result
                ),
                extractTags(
                        result.tags()
                ),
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
                license.trim()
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
         * Keep this conservative until publication has
         * first-class attribution handling.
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

        return parts.isEmpty()
                ? "Openverse image"
                : String.join(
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

    private boolean hasCredentials() {
        return !clientId.isBlank()
                && !clientSecret.isBlank();
    }

    private String encodeFormValue(
            String value
    ) {
        return URLEncoder.encode(
                value,
                StandardCharsets.UTF_8
        );
    }

    private String firstNonBlank(
            String... values
    ) {
        for (String value : values) {
            if (value != null
                    && !value.isBlank()) {

                return value;
            }
        }

        return null;
    }

    private void sleep(
            long milliseconds
    ) {
        try {
            Thread.sleep(
                    milliseconds
            );

        } catch (InterruptedException exception) {

            Thread.currentThread()
                    .interrupt();

            throw new IllegalStateException(
                    "Openverse retry interrupted",
                    exception
            );
        }
    }

    private String truncate(
            String value,
            int maxLength
    ) {
        if (value == null) {
            return "";
        }

        if (value.length()
                <= maxLength) {

            return value;
        }

        return value.substring(
                0,
                maxLength
        );
    }

    private String stripTrailingSlash(
            String value
    ) {
        if (value == null
                || value.isBlank()) {

            return "https://api.openverse.org/v1";
        }

        String result =
                value.trim();

        while (result.endsWith("/")) {
            result =
                    result.substring(
                            0,
                            result.length() - 1
                    );
        }

        return result;
    }

    @JsonIgnoreProperties(ignoreUnknown = true)
    private record OpenverseTokenResponse(
            String access_token,
            String token_type,
            Long expires_in,
            String scope
    ) {
        String accessToken() {
            return access_token;
        }

        Long expiresIn() {
            return expires_in;
        }
    }
}