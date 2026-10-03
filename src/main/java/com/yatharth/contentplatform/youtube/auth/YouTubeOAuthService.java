package com.yatharth.contentplatform.youtube.auth;

import com.google.api.client.auth.oauth2.Credential;
import com.google.api.client.extensions.java6.auth.oauth2.AuthorizationCodeInstalledApp;
import com.google.api.client.extensions.jetty.auth.oauth2.LocalServerReceiver;
import com.google.api.client.googleapis.auth.oauth2.GoogleAuthorizationCodeFlow;
import com.google.api.client.googleapis.auth.oauth2.GoogleClientSecrets;
import com.google.api.client.googleapis.javanet.GoogleNetHttpTransport;
import com.google.api.client.http.HttpRequestInitializer;
import com.google.api.client.http.HttpTransport;
import com.google.api.client.json.gson.GsonFactory;
import com.google.api.client.util.store.FileDataStoreFactory;
import com.google.api.services.youtube.YouTube;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

@Service
public class YouTubeOAuthService {

    private static final String APPLICATION_NAME =
            "Content Intelligence Platform";

    private static final GsonFactory JSON_FACTORY =
            GsonFactory.getDefaultInstance();

    private static final List<String> SCOPES =
            List.of(
                    "https://www.googleapis.com/auth/youtube.upload",
                    "https://www.googleapis.com/auth/youtube.force-ssl",
                    "https://www.googleapis.com/auth/youtube.readonly"
            );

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

    @Value("${youtube.oauth.allow-interactive:false}")
    private boolean allowInteractive;

    public YouTube getYouTubeClient() {
        try {
            HttpTransport httpTransport =
                    GoogleNetHttpTransport.newTrustedTransport();

            GoogleClientSecrets clientSecrets =
                    loadClientSecrets();

            Path tokenPath =
                    Files.createDirectories(
                            Path.of(tokensDirectory)
                                    .toAbsolutePath()
                                    .normalize()
                    );

            GoogleAuthorizationCodeFlow flow =
                    new GoogleAuthorizationCodeFlow.Builder(
                            httpTransport,
                            JSON_FACTORY,
                            clientSecrets,
                            SCOPES
                    )
                            .setDataStoreFactory(
                                    new FileDataStoreFactory(
                                            tokenPath.toFile()
                                    )
                            )
                            .setAccessType("offline")
                            .build();

            Credential credential =
                    flow.loadCredential("youtube-user");

            if (credential == null
                    || (
                    credential.getAccessToken() == null
                            && credential.getRefreshToken() == null
            )) {
                if (!allowInteractive) {
                    throw new IllegalStateException(
                            "No stored YouTube OAuth credential was found in "
                                    + tokenPath
                                    + ". Reuse the existing youtube-tokens "
                                    + "directory or temporarily enable interactive OAuth."
                    );
                }

                LocalServerReceiver receiver =
                        new LocalServerReceiver.Builder()
                                .setPort(8888)
                                .build();

                credential =
                        new AuthorizationCodeInstalledApp(
                                flow,
                                receiver
                        ).authorize("youtube-user");
            }

            Credential finalCredential = credential;

            HttpRequestInitializer requestInitializer =
                    request -> {
                        finalCredential.initialize(request);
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
