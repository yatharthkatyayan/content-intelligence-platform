package com.yatharth.contentplatform.source.anime;

import com.yatharth.contentplatform.source.anime.dto.IngestLocalAnimeEpisodeRequest;
import com.yatharth.contentplatform.source.anime.dto.LocalAnimeEpisodeResponse;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.util.List;

@Service
@RequiredArgsConstructor
@Slf4j
public class LocalAnimeEpisodeIngestionService {

    private final LocalAnimeMediaClient mediaClient;
    private final LocalAnimeEpisodePersistenceService persistenceService;

    public LocalAnimeEpisodeResponse ingest(IngestLocalAnimeEpisodeRequest request) {
        log.info("[ANIME-INGEST] Started. animeName={}, episodeName={}, episodeNumber={}, relativePath={}, requestedSubtitleStream={}",
                request.animeName(), request.episodeName(), request.episodeNumber(),
                request.relativePath(), request.subtitleStreamIndex());
        LocalAnimeMediaClient.Inspection inspection = mediaClient.inspect(request.relativePath());
        log.info("[ANIME-INGEST] Inspection complete. durationSeconds={}, resolution={}x{}, tracks={}",
                inspection.durationSeconds(), inspection.width(), inspection.height(), inspection.tracks().size());
        boolean hasSubtitleTrack = inspection.tracks().stream()
                .anyMatch(track ->
                        track.type() != null
                                && "subtitle".equalsIgnoreCase(track.type())
                );

        LocalAnimeMediaClient.Transcript transcript = null;

        if (request.subtitleStreamIndex() != null || hasSubtitleTrack) {
            transcript = mediaClient.transcript(
                    request.relativePath(),
                    request.subtitleStreamIndex()
            );
            log.info("[ANIME-INGEST] Transcript extracted. subtitleStream={}, language={}, title={}, cueCount={}",
                    transcript.subtitleStreamIndex(), transcript.language(), transcript.title(), transcript.cues().size());
        } else {
            log.info(
                    "[ANIME-INGEST] No subtitle stream found. Ingesting metadata only; workflow ANALYSIS_PROXY runs first, then AUDIO_PREPROCESSING creates the episode transcript with WhisperX."
            );
        }
        String sourceUrl = toLocalMediaUrl(request.relativePath());
        LocalAnimeEpisodePersistenceService.PersistedEpisode persisted = persistenceService.persist(
                request,
                sourceUrl,
                inspection,
                transcript
        );
        log.info("[ANIME-INGEST] Persistence complete. sourceContentId={}, reusedExisting={}, segmentCount={}",
                persisted.sourceContentId(), persisted.reusedExisting(), persisted.segmentCount());

        List<LocalAnimeEpisodeResponse.MediaTrack> tracks = inspection.tracks().stream()
                .map(track -> new LocalAnimeEpisodeResponse.MediaTrack(
                        track.index(),
                        track.type(),
                        track.codec(),
                        track.language(),
                        track.title()
                ))
                .toList();

        return new LocalAnimeEpisodeResponse(
                persisted.sourceContentId(),
                "LOCAL_ANIME",
                persisted.title(),
                sourceUrl,
                persisted.reusedExisting(),
                inspection.durationSeconds(),
                inspection.width(),
                inspection.height(),
                inspection.frameRate(),
                transcript == null ? null : transcript.subtitleStreamIndex(),
                transcript == null ? null : transcript.language(),
                transcript == null ? null : transcript.title(),
                persisted.segmentCount(),
                tracks
        );
    }

    private String toLocalMediaUrl(String relativePath) {
        String normalized = relativePath.replace('\\', '/');
        return "local-media:///" + URLEncoder.encode(normalized, StandardCharsets.UTF_8)
                .replace("+", "%20");
    }
}
