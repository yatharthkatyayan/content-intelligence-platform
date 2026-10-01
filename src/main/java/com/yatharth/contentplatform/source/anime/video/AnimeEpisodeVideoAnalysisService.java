package com.yatharth.contentplatform.source.anime.video;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.content.moment.creative.CreativeScene;
import com.yatharth.contentplatform.content.moment.render.VideoShotEdit;
import com.yatharth.contentplatform.source.anime.LocalAnimeMediaClient;
import com.yatharth.contentplatform.source.anime.workflow.AnimeEpisodeWorkflowProperties;
import com.yatharth.contentplatform.source.entity.SourceContent;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

@Service
@RequiredArgsConstructor
@Slf4j
public class AnimeEpisodeVideoAnalysisService {

    static final String ANALYSIS_VERSION = "anime-shot-v1";
    private static final String LOCAL_MEDIA_PREFIX = "local-media:///";

    private final AnimeEpisodeVideoAnalysisRepository repository;
    private final AnimeEpisodeVideoAnalysisChunkRepository chunkRepository;
    private final LocalAnimeMediaClient mediaClient;
    private final ObjectMapper objectMapper;
    private final AnimeEpisodeWorkflowProperties workflowProperties;

    public PreprocessResult preprocess(SourceContent sourceContent) {
        validateSource(sourceContent);

        String relativePath = relativePath(sourceContent.getUrl());
        LocalAnimeMediaClient.Inspection inspection = mediaClient.inspect(relativePath);

        AnimeEpisodeVideoAnalysis cached = repository
                .findBySourceContentIdAndSourceFingerprintAndAnalysisVersion(
                        sourceContent.getId(),
                        inspection.sourceFingerprint(),
                        ANALYSIS_VERSION
                )
                .orElse(null);

        if (cached != null) {
            List<VideoShotEdit> edits = deserialize(cached.getEditsJson());
            log.info(
                    "[ANIME-VIDEO-PREPROCESS] Cache hit. sourceContentId={}, edits={}, version={}",
                    sourceContent.getId(),
                    edits.size(),
                    ANALYSIS_VERSION
            );
            return new PreprocessResult(
                    inspection.durationSeconds(),
                    cached.getChunkSeconds(),
                    edits.size(),
                    true
            );
        }

        int chunkSeconds = Math.max(15, workflowProperties.videoChunkSeconds());
        List<LocalAnimeMediaClient.ShotAnalysisSceneRequest> chunks =
                buildChunks(inspection.durationSeconds(), chunkSeconds);
        List<VideoShotEdit> allEdits = new ArrayList<>();
        int cacheHits = 0;
        int analyzedChunks = 0;

        for (int index = 0; index < chunks.size(); index++) {
            LocalAnimeMediaClient.ShotAnalysisSceneRequest chunk = chunks.get(index);

            AnimeEpisodeVideoAnalysisChunk cachedChunk = chunkRepository
                    .findBySourceContentIdAndSourceFingerprintAndAnalysisVersionAndStartTimeSecondsAndEndTimeSeconds(
                            sourceContent.getId(),
                            inspection.sourceFingerprint(),
                            ANALYSIS_VERSION,
                            chunk.startTimeSeconds(),
                            chunk.endTimeSeconds()
                    )
                    .orElse(null);

            if (cachedChunk != null) {
                List<VideoShotEdit> cachedEdits = deserialize(cachedChunk.getEditsJson());
                allEdits.addAll(cachedEdits);
                cacheHits++;

                log.info(
                        "[ANIME-VIDEO-PREPROCESS] Chunk cache hit. sourceContentId={}, chunk={}/{}, window={}..{}, edits={}",
                        sourceContent.getId(),
                        index + 1,
                        chunks.size(),
                        chunk.startTimeSeconds(),
                        chunk.endTimeSeconds(),
                        cachedEdits.size()
                );
                continue;
            }

            log.info(
                    "[ANIME-VIDEO-PREPROCESS] Analyzing chunk. sourceContentId={}, chunk={}/{}, window={}..{}",
                    sourceContent.getId(),
                    index + 1,
                    chunks.size(),
                    chunk.startTimeSeconds(),
                    chunk.endTimeSeconds()
            );

            LocalAnimeMediaClient.ShotAnalysis analysis =
                    mediaClient.shotAnalysis(relativePath, List.of(chunk));

            List<VideoShotEdit> chunkEdits = toVideoShotEdits(analysis);
            persistChunk(
                    sourceContent.getId(),
                    inspection.sourceFingerprint(),
                    chunk,
                    chunkEdits
            );

            allEdits.addAll(chunkEdits);
            analyzedChunks++;

            log.info(
                    "[ANIME-VIDEO-PREPROCESS] Chunk complete and cached. sourceContentId={}, chunk={}/{}, window={}..{}, edits={}",
                    sourceContent.getId(),
                    index + 1,
                    chunks.size(),
                    chunk.startTimeSeconds(),
                    chunk.endTimeSeconds(),
                    chunkEdits.size()
            );
        }

        allEdits.sort(
                Comparator.comparing(
                        VideoShotEdit::startTimeSeconds,
                        Comparator.nullsLast(Double::compareTo)
                )
        );

        AnimeEpisodeVideoAnalysis entity = new AnimeEpisodeVideoAnalysis();
        entity.setSourceContentId(sourceContent.getId());
        entity.setSourceFingerprint(inspection.sourceFingerprint());
        entity.setAnalysisVersion(ANALYSIS_VERSION);
        entity.setEpisodeDurationSeconds(inspection.durationSeconds());
        entity.setChunkSeconds(chunkSeconds);
        entity.setEditCount(allEdits.size());
        entity.setEditsJson(serialize(allEdits));
        repository.saveAndFlush(entity);

        log.info(
                "[ANIME-VIDEO-PREPROCESS] Complete. sourceContentId={}, durationSeconds={}, chunks={}, analyzedChunks={}, cacheHits={}, edits={}",
                sourceContent.getId(),
                inspection.durationSeconds(),
                chunks.size(),
                analyzedChunks,
                cacheHits,
                allEdits.size()
        );

        return new PreprocessResult(
                inspection.durationSeconds(),
                chunkSeconds,
                allEdits.size(),
                false
        );
    }

    public EpisodeAnalysisSnapshot findCachedEpisodeAnalysis(
            SourceContent sourceContent,
            String sourceFingerprint
    ) {
        if (sourceContent == null || sourceContent.getId() == null) {
            throw new IllegalArgumentException(
                    "Persisted source content is required for video analysis cache lookup"
            );
        }
        if (sourceFingerprint == null || sourceFingerprint.isBlank()) {
            throw new IllegalArgumentException(
                    "Source fingerprint is required for video analysis cache lookup"
            );
        }

        AnimeEpisodeVideoAnalysis cached = repository
                .findBySourceContentIdAndSourceFingerprintAndAnalysisVersion(
                        sourceContent.getId(),
                        sourceFingerprint,
                        ANALYSIS_VERSION
                )
                .orElse(null);

        if (cached == null) {
            return null;
        }

        List<VideoShotEdit> edits = deserialize(cached.getEditsJson());

        return new EpisodeAnalysisSnapshot(
                cached.getSourceFingerprint(),
                cached.getAnalysisVersion(),
                cached.getEpisodeDurationSeconds(),
                cached.getChunkSeconds(),
                cached.getEditCount(),
                edits
        );
    }

    public List<VideoShotEdit> findEditsForScenes(
            SourceContent sourceContent,
            List<CreativeScene> scenes
    ) {
        if (sourceContent == null || scenes == null || scenes.isEmpty()) {
            return List.of();
        }

        validateSource(sourceContent);

        String relativePath = relativePath(sourceContent.getUrl());
        LocalAnimeMediaClient.Inspection inspection = mediaClient.inspect(relativePath);

        AnimeEpisodeVideoAnalysis cached = repository
                .findBySourceContentIdAndSourceFingerprintAndAnalysisVersion(
                        sourceContent.getId(),
                        inspection.sourceFingerprint(),
                        ANALYSIS_VERSION
                )
                .orElse(null);

        if (cached == null) {
            return List.of();
        }

        List<VideoShotEdit> episodeEdits = deserialize(cached.getEditsJson());
        List<VideoShotEdit> selected = new ArrayList<>();

        for (CreativeScene scene : scenes) {
            if (scene == null
                    || !("PLAY_SOURCE".equals(scene.type())
                    || "NARRATION_OVER_SOURCE".equals(scene.type()))
                    || scene.sourceStartTimeSeconds() == null
                    || scene.sourceEndTimeSeconds() == null
                    || scene.sourceEndTimeSeconds() <= scene.sourceStartTimeSeconds()) {
                continue;
            }

            for (VideoShotEdit edit : episodeEdits) {
                if (edit == null
                        || edit.startTimeSeconds() == null
                        || edit.endTimeSeconds() == null
                        || edit.endTimeSeconds() <= scene.sourceStartTimeSeconds()
                        || edit.startTimeSeconds() >= scene.sourceEndTimeSeconds()) {
                    continue;
                }

                double start = Math.max(
                        scene.sourceStartTimeSeconds(),
                        edit.startTimeSeconds()
                );
                double end = Math.min(
                        scene.sourceEndTimeSeconds(),
                        edit.endTimeSeconds()
                );

                if (end <= start) {
                    continue;
                }

                selected.add(new VideoShotEdit(
                        scene.order(),
                        start,
                        end,
                        edit.framing(),
                        edit.motion(),
                        edit.faceCount(),
                        edit.focusX(),
                        edit.confidence()
                ));
            }
        }

        return List.copyOf(selected);
    }


    private List<VideoShotEdit> toVideoShotEdits(
            LocalAnimeMediaClient.ShotAnalysis analysis
    ) {
        if (analysis == null || analysis.edits() == null || analysis.edits().isEmpty()) {
            return List.of();
        }

        List<VideoShotEdit> edits = new ArrayList<>();
        for (LocalAnimeMediaClient.ShotEdit edit : analysis.edits()) {
            if (edit == null) {
                continue;
            }
            edits.add(new VideoShotEdit(
                    edit.sceneOrder(),
                    edit.startTimeSeconds(),
                    edit.endTimeSeconds(),
                    edit.framing(),
                    edit.motion(),
                    edit.faceCount(),
                    edit.focusX(),
                    edit.confidence()
            ));
        }
        return List.copyOf(edits);
    }

    private void persistChunk(
            Long sourceContentId,
            String sourceFingerprint,
            LocalAnimeMediaClient.ShotAnalysisSceneRequest chunk,
            List<VideoShotEdit> edits
    ) {
        AnimeEpisodeVideoAnalysisChunk entity = new AnimeEpisodeVideoAnalysisChunk();
        entity.setSourceContentId(sourceContentId);
        entity.setSourceFingerprint(sourceFingerprint);
        entity.setAnalysisVersion(ANALYSIS_VERSION);
        entity.setStartTimeSeconds(chunk.startTimeSeconds());
        entity.setEndTimeSeconds(chunk.endTimeSeconds());
        entity.setEditCount(edits.size());
        entity.setEditsJson(serialize(edits));
        chunkRepository.saveAndFlush(entity);
    }

    List<LocalAnimeMediaClient.ShotAnalysisSceneRequest> buildChunks(
            double durationSeconds,
            int chunkSeconds
    ) {
        if (!Double.isFinite(durationSeconds) || durationSeconds <= 0) {
            throw new IllegalArgumentException(
                    "Anime episode duration must be positive for video preprocessing"
            );
        }
        if (chunkSeconds <= 0) {
            throw new IllegalArgumentException(
                    "Anime video preprocessing chunkSeconds must be positive"
            );
        }

        List<LocalAnimeMediaClient.ShotAnalysisSceneRequest> chunks =
                new ArrayList<>();

        double start = 0.0;
        int order = 0;

        while (start < durationSeconds) {
            double end = Math.min(durationSeconds, start + chunkSeconds);
            chunks.add(new LocalAnimeMediaClient.ShotAnalysisSceneRequest(
                    order++,
                    roundMillis(start),
                    roundMillis(end)
            ));
            if (end >= durationSeconds) {
                break;
            }
            start = end;
        }

        return List.copyOf(chunks);
    }

    private void validateSource(SourceContent sourceContent) {
        if (sourceContent.getId() == null
                || sourceContent.getUrl() == null
                || !sourceContent.getUrl().startsWith(LOCAL_MEDIA_PREFIX)) {
            throw new IllegalArgumentException(
                    "Anime video preprocessing requires persisted local-media source content"
            );
        }
    }

    private String relativePath(String sourceUrl) {
        return URLDecoder.decode(
                sourceUrl.substring(LOCAL_MEDIA_PREFIX.length()),
                StandardCharsets.UTF_8
        ).replace('\\', '/');
    }

    private String serialize(List<VideoShotEdit> edits) {
        try {
            return objectMapper.writeValueAsString(edits);
        } catch (JsonProcessingException exception) {
            throw new IllegalStateException(
                    "Failed to serialize anime episode video analysis",
                    exception
            );
        }
    }

    private List<VideoShotEdit> deserialize(String json) {
        try {
            return objectMapper.readValue(
                    json,
                    new TypeReference<List<VideoShotEdit>>() {
                    }
            );
        } catch (JsonProcessingException exception) {
            throw new IllegalStateException(
                    "Failed to deserialize anime episode video analysis",
                    exception
            );
        }
    }

    private double roundMillis(double value) {
        return Math.round(value * 1000.0) / 1000.0;
    }

    public record EpisodeAnalysisSnapshot(
            String sourceFingerprint,
            String analysisVersion,
            double episodeDurationSeconds,
            int chunkSeconds,
            int editCount,
            List<VideoShotEdit> edits
    ) {
    }

    public record PreprocessResult(
            double episodeDurationSeconds,
            int chunkSeconds,
            int editCount,
            boolean cacheHit
    ) {
    }
}
