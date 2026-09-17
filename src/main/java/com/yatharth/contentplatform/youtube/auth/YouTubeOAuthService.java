package com.yatharth.contentplatform.youtube.auth;

import com.google.api.client.auth.oauth2.Credential;
import com.google.api.client.extensions.java6.auth.oauth2.AuthorizationCodeInstalledApp;
import com.google.api.client.extensions.jetty.auth.oauth2.LocalServerReceiver;
import com.google.api.client.googleapis.auth.oauth2.GoogleAuthorizationCodeFlow;
import com.google.api.client.googleapis.auth.oauth2.GoogleClientSecrets;
import com.google.api.client.googleapis.javanet.GoogleNetHttpTransport;
import com.google.api.client.http.HttpRequest;
import com.google.api.client.http.HttpRequestInitializer;
import com.google.api.client.http.HttpTransport;
import com.google.api.client.json.gson.GsonFactory;
import com.google.api.client.util.store.FileDataStoreFactory;
import com.google.api.services.youtube.YouTube;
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
                    "https://www.googleapis.com/auth/youtube.readonly"
            );

    private static final String CREDENTIALS_RESOURCE =
            "/youtube/client_secret.json";

    private static final Path TOKENS_DIRECTORY =
            Path.of("youtube-tokens");

    private static final int CONNECT_TIMEOUT_MILLIS =
            60_000;

    private static final int READ_TIMEOUT_MILLIS =
            30 * 60 * 1000;

    private static final int WRITE_TIMEOUT_MILLIS =
            30 * 60 * 1000;

    public YouTube getYouTubeClient() {

        try {

            HttpTransport httpTransport =
                    GoogleNetHttpTransport.newTrustedTransport();

            GoogleClientSecrets clientSecrets;

            try (InputStream inputStream =
                         getClass()
                                 .getResourceAsStream(CREDENTIALS_RESOURCE)) {

                if (inputStream == null) {
                    throw new IllegalStateException(
                            "YouTube OAuth client_secret.json not found at "
                                    + CREDENTIALS_RESOURCE
                    );
                }

                clientSecrets =
                        GoogleClientSecrets.load(
                                JSON_FACTORY,
                                new InputStreamReader(inputStream)
                        );
            }

            GoogleAuthorizationCodeFlow flow =
                    new GoogleAuthorizationCodeFlow.Builder(
                            httpTransport,
                            JSON_FACTORY,
                            clientSecrets,
                            SCOPES
                    )
                            .setDataStoreFactory(
                                    new FileDataStoreFactory(
                                            Files.createDirectories(
                                                    TOKENS_DIRECTORY
                                            ).toFile()
                                    )
                            )
                            .setAccessType("offline")
                            .build();

            LocalServerReceiver receiver =
                    new LocalServerReceiver.Builder()
                            .setPort(8888)
                            .build();

            Credential credential =
                    new AuthorizationCodeInstalledApp(
                            flow,
                            receiver
                    ).authorize("youtube-user");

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
}