package com.yatharth.contentplatform.source.anime;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.source.entity.SourceContent;
import lombok.RequiredArgsConstructor;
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
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ConcurrentMap;

@Component
@RequiredArgsConstructor
@Slf4j
public class AnimeEpisodeContextProvider {

    private static final Duration REQUEST_TIMEOUT = Duration.ofSeconds(8);
    private static final int MAX_SYNOPSIS_LENGTH = 1_200;

    private final ObjectMapper objectMapper;

    @Value("${anime.context.jikan-base-url:https://api.jikan.moe/v4}")
    private String jikanBaseUrl;

    private final ConcurrentMap<String, AnimeEpisodeContext> contextCache =
            new ConcurrentHashMap<>();

    private final HttpClient httpClient = HttpClient.newBuilder()
            .version(HttpClient.Version.HTTP_1_1)
            .connectTimeout(Duration.ofSeconds(4))
            .build();

    public AnimeEpisodeContext resolve(SourceContent sourceContent) {
        if (!isAnimeSource(sourceContent)) {
            return AnimeEpisodeContext.notAnime();
        }

        String animeName = sourceContent.getAuthorName();
        if (animeName == null || animeName.isBlank()) {
            animeName = sourceContent.getTitle();
        }

        String lookupName = animeName;
        return contextCache.computeIfAbsent(
                lookupName.trim().toLowerCase(),
                ignored -> lookup(lookupName, sourceContent.getTitle())
        );
    }

    public boolean isAnimeSource(SourceContent sourceContent) {
        return sourceContent != null
                && sourceContent.getUrl() != null
                && sourceContent.getUrl().startsWith("local-media:///");
    }

    private AnimeEpisodeContext lookup(String animeName, String episodeLabel) {
        try {
            String query = URLEncoder.encode(animeName, StandardCharsets.UTF_8);
            URI uri = URI.create(jikanBaseUrl + "/anime?q=" + query + "&limit=1&sfw=true");
            HttpRequest request = HttpRequest.newBuilder()
                    .uri(uri)
                    .version(HttpClient.Version.HTTP_1_1)
                    .timeout(REQUEST_TIMEOUT)
                    .header("Accept", "application/json")
                    .GET()
                    .build();
            HttpResponse<String> response = httpClient.send(
                    request,
                    HttpResponse.BodyHandlers.ofString(StandardCharsets.UTF_8)
            );

            if (response.statusCode() < 200 || response.statusCode() >= 300) {
                log.warn("[ANIME-CONTEXT] Metadata lookup unavailable. animeName={}, status={}",
                        animeName, response.statusCode());
                return new AnimeEpisodeContext(true, animeName, episodeLabel, null, null, List.of());
            }

            JsonNode anime = objectMapper.readTree(response.body())
                    .path("data")
                    .path(0);
            if (anime.isMissingNode() || anime.isNull()) {
                return new AnimeEpisodeContext(true, animeName, episodeLabel, null, null, List.of());
            }

            List<String> genres = new ArrayList<>();
            for (JsonNode genre : anime.path("genres")) {
                String name = text(genre, "name");
                if (name != null) {
                    genres.add(name);
                }
            }

            return new AnimeEpisodeContext(
                    true,
                    animeName,
                    episodeLabel,
                    firstNonBlank(text(anime, "title_english"), text(anime, "title")),
                    shorten(text(anime, "synopsis")),
                    genres
            );
        } catch (IOException exception) {
            log.warn("[ANIME-CONTEXT] Metadata lookup failed. animeName={}", animeName, exception);
        } catch (InterruptedException exception) {
            Thread.currentThread().interrupt();
            log.warn("[ANIME-CONTEXT] Metadata lookup interrupted. animeName={}", animeName);
        } catch (RuntimeException exception) {
            log.warn("[ANIME-CONTEXT] Metadata lookup request failed. animeName={}", animeName, exception);
        }

        return new AnimeEpisodeContext(true, animeName, episodeLabel, null, null, List.of());
    }

    private String text(JsonNode node, String field) {
        String value = node.path(field).asText(null);
        return value == null || value.isBlank() ? null : value.trim();
    }

    private String shorten(String value) {
        if (value == null || value.length() <= MAX_SYNOPSIS_LENGTH) {
            return value;
        }
        return value.substring(0, MAX_SYNOPSIS_LENGTH - 1) + "…";
    }

    private String firstNonBlank(String first, String second) {
        return first == null || first.isBlank() ? second : first;
    }
}
