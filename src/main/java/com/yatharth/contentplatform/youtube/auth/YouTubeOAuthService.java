package com.yatharth.contentplatform.youtube.auth;

import com.google.api.client.auth.oauth2.Credential;
import com.google.api.client.googleapis.auth.oauth2.GoogleAuthorizationCodeFlow;
import com.google.api.client.googleapis.auth.oauth2.GoogleClientSecrets;
import com.google.api.client.googleapis.auth.oauth2.GoogleTokenResponse;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.google.api.client.googleapis.javanet.GoogleNetHttpTransport;
import com.google.api.client.http.HttpRequestInitializer;
import com.google.api.client.http.HttpResponseException;
import com.google.api.client.http.GenericUrl;
import com.google.api.client.http.HttpTransport;
import com.google.api.client.http.UrlEncodedContent;
import com.google.api.client.json.gson.GsonFactory;
import com.google.api.client.util.store.FileDataStoreFactory;
import com.google.api.services.youtube.YouTube;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.SecureRandom;
import java.time.Duration;
import java.time.Instant;
import java.util.Base64;
import java.util.List;
import java.util.Map;
import java.util.Arrays;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;

@Service
public class YouTubeOAuthService {

    private static final String APPLICATION_NAME =
            "Content Intelligence Platform";

    private static final String USER_KEY =
            "youtube-user";

    private static final Duration AUTH_STATE_TTL =
            Duration.ofMinutes(15);

    private static final int MAX_PENDING_AUTHORIZATIONS = 20;

    private final SecureRandom authorizationRandom = new SecureRandom();

    private final Map<String, PendingAuthorization> pendingAuthorizations =
            new ConcurrentHashMap<>();

    private record PendingAuthorization(
            Instant createdAt,
            boolean publicationScopes
    ) {}

    static boolean isAuthorizationStateCurrent(Instant createdAt, Instant now) {
        return createdAt != null
                && !createdAt.isAfter(now)
                && now.isBefore(createdAt.plus(AUTH_STATE_TTL));
    }

    private static final GsonFactory JSON_FACTORY =
            GsonFactory.getDefaultInstance();

    private static final List<String> READ_ONLY_SCOPES =
            List.of(
                    "https://www.googleapis.com/auth/youtube.readonly",
                    "https://www.googleapis.com/auth/yt-analytics.readonly"
            );

    /*
     * Publishing scopes are opt-in and independent from the actual upload/
     * publication write gate. Enabling OAuth scopes alone cannot upload or
     * publish a video.
     */
    static List<String> requestedScopes(boolean publicationScopesEnabled) {
        if (!publicationScopesEnabled) {
            return READ_ONLY_SCOPES;
        }

        return List.of(
                "https://www.googleapis.com/auth/youtube.readonly",
                "https://www.googleapis.com/auth/yt-analytics.readonly",
                "https://www.googleapis.com/auth/youtube.upload",
                "https://www.googleapis.com/auth/youtube.force-ssl"
        );
    }

    static List<String> requestedScopes() {
        return requestedScopes(false);
    }

    private static final String LEGACY_CREDENTIALS_RESOURCE =
            "/youtube/client_secret.json";

    private static final int CONNECT_TIMEOUT_MILLIS =
            60_000;

    private static final int READ_TIMEOUT_MILLIS =
            30 * 60 * 1000;

    private static final int WRITE_TIMEOUT_MILLIS =
            30 * 60 * 1000;

    @Value("${youtube.oauth.client-secret-path:}")
    private String clientSecretPath;

    @Value("${youtube.oauth.tokens-directory:youtube-tokens}")
    private String tokensDirectory;

    @Value(
            "${youtube.oauth.redirect-uri:"
                    + "http://localhost:8080/api/v1/youtube/oauth/callback}"
    )
    private String redirectUri;

    @Value("${youtube.oauth.publication-scopes-enabled:false}")
    private boolean publicationScopesEnabled;

    public YouTube getYouTubeClient() {
        try {
            HttpTransport httpTransport =
                    GoogleNetHttpTransport.newTrustedTransport();

            Credential credential =
                    loadCredential(httpTransport);

            HttpRequestInitializer requestInitializer =
                    request -> {
                        credential.initialize(request);
                        request.setConnectTimeout(
                                CONNECT_TIMEOUT_MILLIS
                        );
                        request.setReadTimeout(
                                READ_TIMEOUT_MILLIS
                        );
                        request.setWriteTimeout(
                                WRITE_TIMEOUT_MILLIS
                        );
                    };

            return new YouTube.Builder(
                    httpTransport,
                    JSON_FACTORY,
                    requestInitializer
            )
                    .setApplicationName(APPLICATION_NAME)
                    .build();

        } catch (Exception exception) {
            throw new IllegalStateException(
                    "Failed to initialize YouTube OAuth client",
                    exception
            );
        }
    }

    /**
     * Performs a diagnostic-only HTTPS scope inspection. Access and refresh
     * tokens are never returned to clients, logs or the control issue bridge.
     * This does not upload or modify any YouTube video.
     */
    public Map<String, Object> getAuthorizedScopeStatus() {
        String token = getAuthorizedAccessToken();
        try {
            HttpTransport transport =
                    GoogleNetHttpTransport.newTrustedTransport();
            var request = transport.createRequestFactory()
                    .buildPostRequest(
                            new GenericUrl(
                                    "https://oauth2.googleapis.com/tokeninfo"
                            ),
                            new UrlEncodedContent(
                                    Map.of("access_token", token)
                            )
                    );
            request.setConnectTimeout(15_000);
            request.setReadTimeout(15_000);

            var response = request.execute();
            try {
                JsonNode result = new ObjectMapper()
                        .readTree(response.getContent());
                String scopeText = result.path("scope").asText("");
                if (scopeText.isBlank()) {
                    throw new IllegalStateException(
                            "Google scope inspection returned no scopes"
                    );
                }
                return summarizeGrantedScopes(
                        Set.copyOf(
                                Arrays.asList(scopeText.trim().split("\\s+"))
                        )
                );
            } finally {
                response.disconnect();
            }
        } catch (Exception exception) {
            // Never include tokeninfo request URLs, token values, or raw
            // Google response bodies in operator-visible error messages.
            throw new IllegalStateException(
                    "Unable to verify granted YouTube OAuth scopes "
                            + "using Google's token inspection endpoint"
            );
        }
    }

    static Map<String, Object> summarizeGrantedScopes(
            Set<String> scopes
    ) {
        boolean upload = scopes.contains(
                "https://www.googleapis.com/auth/youtube.upload"
        );
        boolean manage = scopes.contains(
                "https://www.googleapis.com/auth/youtube.force-ssl"
        );
        return Map.of(
                "authorized", true,
                "grantedScopes", scopes.stream().sorted().toList(),
                "uploadScopeGranted", upload,
                "manageScopeGranted", manage,
                "publishingScopesGranted", upload && manage
        );
    }

    public synchronized String getAuthorizedAccessToken() {
        try {
            HttpTransport httpTransport =
                    GoogleNetHttpTransport.newTrustedTransport();

            Credential credential =
                    loadCredential(httpTransport);

            Long expiresInSeconds = credential.getExpiresInSeconds();
            boolean refreshNeeded =
                    credential.getAccessToken() == null
                            || (
                            expiresInSeconds != null
                                    && expiresInSeconds <= 60L
                    );

            if (refreshNeeded && !credential.refreshToken()) {
                throw new IllegalStateException(
                        "Stored YouTube OAuth credential could not be refreshed. "
                                + "Re-authorize the channel."
                );
            }

            if (credential.getAccessToken() == null
                    || credential.getAccessToken().isBlank()) {
                throw new IllegalStateException(
                        "YouTube OAuth credential has no access token"
                );
            }

            return credential.getAccessToken();
        } catch (Exception exception) {
            throw new IllegalStateException(
                    "Failed to initialize YouTube OAuth access token",
                    exception
            );
        }
    }

    private Credential loadCredential(
            HttpTransport httpTransport
    ) throws Exception {
        GoogleAuthorizationCodeFlow flow =
                buildFlow(httpTransport);

        Credential credential =
                flow.loadCredential(USER_KEY);

        if (credential == null
                || (
                credential.getAccessToken() == null
                        && credential.getRefreshToken() == null
        )) {
            throw new IllegalStateException(
                    "No stored YouTube OAuth credential was found. "
                            + "Open /api/v1/youtube/oauth/start "
                            + "once to authorize the channel."
            );
        }

        return credential;
    }

    public synchronized boolean revokeStoredCredential() {
        try {
            HttpTransport httpTransport =
                    GoogleNetHttpTransport.newTrustedTransport();

            GoogleAuthorizationCodeFlow flow =
                    buildFlow(httpTransport);

            Credential credential =
                    flow.loadCredential(USER_KEY);

            if (credential == null) {
                return false;
            }

            String token =
                    credential.getRefreshToken() != null
                            && !credential.getRefreshToken().isBlank()
                            ? credential.getRefreshToken()
                            : credential.getAccessToken();

            if (token != null && !token.isBlank()) {
                var request =
                        httpTransport.createRequestFactory()
                                .buildPostRequest(
                                        new GenericUrl(
                                                "https://oauth2.googleapis.com/revoke"
                                        ),
                                        new UrlEncodedContent(
                                                Map.of("token", token)
                                        )
                                );

                try {
                    var response = request.execute();
                    try {
                        if (!response.isSuccessStatusCode()) {
                            throw new IllegalStateException(
                                    "Google OAuth revocation returned HTTP "
                                            + response.getStatusCode()
                            );
                        }
                    } finally {
                        response.disconnect();
                    }
                } catch (HttpResponseException exception) {
                    if (exception.getStatusCode() != 400) {
                        throw exception;
                    }
                    // Google returns 400 for an invalid/already-revoked token.
                    // In that case the remote credential is already unusable,
                    // so clear our persisted local grant and require a fresh
                    // authorization with the current read-only scopes.
                }
            }

            flow.getCredentialDataStore().delete(USER_KEY);
            return true;
        } catch (Exception exception) {
            throw new IllegalStateException(
                    "Failed to revoke stored YouTube OAuth credential",
                    exception
            );
        }
    }

    public synchronized String createAuthorizationUrl() {
        return createAuthorizationUrl(false);
    }

    /**
     * An explicit publishing consent request never changes the read-only
     * default and never enables the independent publication write switch.
     */
    public synchronized String createAuthorizationUrl(
            boolean requestPublicationScopes
    ) {
        try {
            HttpTransport httpTransport =
                    GoogleNetHttpTransport.newTrustedTransport();

            boolean usePublicationScopes =
                    requestPublicationScopes || publicationScopesEnabled;

            GoogleAuthorizationCodeFlow flow =
                    buildFlow(httpTransport, usePublicationScopes);

            Instant now = Instant.now();
            pendingAuthorizations.entrySet().removeIf(entry ->
                    !isAuthorizationStateCurrent(
                            entry.getValue().createdAt(), now
                    )
            );

            if (pendingAuthorizations.size() >= MAX_PENDING_AUTHORIZATIONS) {
                throw new IllegalStateException(
                        "Too many pending YouTube authorization attempts"
                );
            }

            byte[] nonce = new byte[32];
            authorizationRandom.nextBytes(nonce);
            String state = Base64.getUrlEncoder()
                    .withoutPadding()
                    .encodeToString(nonce);

            pendingAuthorizations.put(
                    state,
                    new PendingAuthorization(now, usePublicationScopes)
            );

            return flow.newAuthorizationUrl()
                    .setRedirectUri(redirectUri)
                    .setState(state)
                    .set("prompt", "consent")
                    .set("include_granted_scopes", "true")
                    .build();
        } catch (Exception exception) {
            throw new IllegalStateException(
                    "Failed to create YouTube OAuth authorization URL",
                    exception
            );
        }
    }

    public synchronized void authorize(String code, String state) {
        if (code == null || code.isBlank()) {
            throw new IllegalArgumentException(
                    "YouTube OAuth authorization code is required"
            );
        }
        if (state == null || state.isBlank()) {
            throw new IllegalArgumentException(
                    "YouTube OAuth state is required"
            );
        }

        PendingAuthorization pending = pendingAuthorizations.remove(state);
        if (pending == null
                || !isAuthorizationStateCurrent(
                        pending.createdAt(), Instant.now()
                )) {
            throw new IllegalArgumentException(
                    "Invalid, expired or already-used YouTube OAuth state; "
                            + "start authorization again"
            );
        }

        try {
            HttpTransport httpTransport =
                    GoogleNetHttpTransport.newTrustedTransport();

            GoogleAuthorizationCodeFlow flow =
                    buildFlow(httpTransport, pending.publicationScopes());

            GoogleTokenResponse tokenResponse =
                    flow.newTokenRequest(code.trim())
                            .setRedirectUri(redirectUri)
                            .execute();

            if (tokenResponse.getRefreshToken() == null
                    || tokenResponse.getRefreshToken().isBlank()) {
                throw new IllegalStateException(
                        "Google did not return an offline refresh token; "
                                + "the previous authorization is unchanged"
                );
            }

            // Only replace the stored grant after the new offline token exists.
            flow.createAndStoreCredential(tokenResponse, USER_KEY);

        } catch (Exception exception) {
            throw new IllegalStateException(
                    "Failed to store YouTube OAuth authorization",
                    exception
            );
        }
    }

    private GoogleAuthorizationCodeFlow buildFlow(
            HttpTransport httpTransport
    ) throws Exception {
        return buildFlow(httpTransport, publicationScopesEnabled);
    }

    private GoogleAuthorizationCodeFlow buildFlow(
            HttpTransport httpTransport,
            boolean usePublicationScopes
    ) throws Exception {

        GoogleClientSecrets clientSecrets =
                loadClientSecrets();

        Path tokenPath =
                Files.createDirectories(
                        Path.of(tokensDirectory)
                                .toAbsolutePath()
                                .normalize()
                );

        return new GoogleAuthorizationCodeFlow.Builder(
                httpTransport,
                JSON_FACTORY,
                clientSecrets,
                requestedScopes(usePublicationScopes)
        )
                .setDataStoreFactory(
                        new FileDataStoreFactory(
                                tokenPath.toFile()
                        )
                )
                .setAccessType("offline")
                .build();
    }

    private GoogleClientSecrets loadClientSecrets()
            throws Exception {

        String configuredPath =
                clientSecretPath == null
                        ? ""
                        : clientSecretPath.trim();

        if (!configuredPath.isBlank()) {
            Path path =
                    Path.of(configuredPath)
                            .toAbsolutePath()
                            .normalize();

            if (!Files.isRegularFile(path)) {
                throw new IllegalStateException(
                        "YouTube OAuth client secret file was not found: "
                                + path
                );
            }

            try (InputStream inputStream =
                         Files.newInputStream(path)) {
                return GoogleClientSecrets.load(
                        JSON_FACTORY,
                        new InputStreamReader(inputStream)
                );
            }
        }

        try (InputStream inputStream =
                     getClass()
                             .getResourceAsStream(
                                     LEGACY_CREDENTIALS_RESOURCE
                             )) {

            if (inputStream == null) {
                throw new IllegalStateException(
                        "YouTube OAuth client secret is not configured. "
                                + "Set YOUTUBE_OAUTH_CLIENT_SECRET_PATH "
                                + "or provide "
                                + LEGACY_CREDENTIALS_RESOURCE
                );
            }

            return GoogleClientSecrets.load(
                    JSON_FACTORY,
                    new InputStreamReader(inputStream)
            );
        }
    }
}
