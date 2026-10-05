package com.yatharth.contentplatform.source.anime.transcript.service;

import com.yatharth.contentplatform.content.moment.creative.CreativeScene;
import com.yatharth.contentplatform.source.anime.LocalAnimeMediaClient;
import com.yatharth.contentplatform.source.entity.SourceContent;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

@Service
@RequiredArgsConstructor
@Slf4j
public class AnimeDubTranscriptCacheService {

    static final double TRANSCRIPTION_CONTEXT_SECONDS = 6.0;
    private static final double RANGE_EPSILON_SECONDS = 0.001;
    private static final double MIN_PREPROCESS_CHUNK_SECONDS = 15.0;
    private static final double MAX_PREPROCESS_CHUNK_SECONDS = 300.0;
    private static final String LOCAL_MEDIA_PREFIX = "local-media:///";

    private final LocalAnimeMediaClient mediaClient;
    private final AnimeDubTranscriptPersistenceService persistenceService;

    private final Map<Long, Object> sourceLocks = new ConcurrentHashMap<>();

    public List<AnimeDubTranscriptSnapshot> getOrCreateForScenes(
            SourceContent sourceContent,
            List<CreativeScene> scenes
    ) {
        validateSourceContent(sourceContent);

        List<TimeWindow> unboundedWindows = bufferedPlaySourceWindows(
                scenes,
                Double.POSITIVE_INFINITY
        );
        if (unboundedWindows.isEmpty()) {
            return List.of();
        }

        Long sourceContentId = sourceContent.getId();
        Object lock = sourceLocks.computeIfAbsent(sourceContentId, ignored -> new Object());

        synchronized (lock) {
            String relativePath = relativePath(sourceContent.getUrl());
            LocalAnimeMediaClient.Inspection inspection = mediaClient.inspect(relativePath);
            List<TimeWindow> windows = bufferedPlaySourceWindows(
                    scenes,
                    inspection.durationSeconds()
            );

            List<AnimeDubTranscriptSnapshot> snapshots = new ArrayList<>(windows.size());
            for (TimeWindow window : windows) {
                snapshots.add(getOrCreateWindowLocked(
                        sourceContent,
                        relativePath,
                        inspection,
                        window.startTimeSeconds(),
                        window.endTimeSeconds()
                ));
            }
            return List.copyOf(snapshots);
        }
    }

    public AnimeDubTranscriptSnapshot importFullEpisode(
            SourceContent sourceContent,
            com.yatharth.contentplatform.source.anime.transcript.AnimeDubTranscriptImportRequest request
    ) {
        validateSourceContent(sourceContent);
        if (request == null
                || request.sourceFingerprint() == null
                || request.sourceFingerprint().isBlank()
                || request.transcriptionConfigFingerprint() == null
                || request.transcriptionConfigFingerprint().isBlank()
                || request.audioStreamIndex() == null
                || request.language() == null
                || request.language().isBlank()
                || request.engine() == null
                || request.engine().isBlank()
                || request.model() == null
                || request.model().isBlank()
                || request.text() == null
                || request.words() == null
                || request.words().isEmpty()) {
            throw new IllegalArgumentException(
                    "Complete GPU transcript import metadata and words are required"
            );
        }
        if (request.windowStartTimeSeconds() != null
                || request.windowEndTimeSeconds() != null) {
            throw new IllegalArgumentException(
                    "GPU transcript import must represent a complete episode"
            );
        }

        String relativePath = relativePath(sourceContent.getUrl());
        LocalAnimeMediaClient.Inspection inspection =
                mediaClient.inspect(relativePath);

        if (!inspection.sourceFingerprint().equals(
                request.sourceFingerprint()
        )) {
            throw new IllegalStateException(
                    "Imported GPU transcript does not match the authoritative local anime source"
            );
        }

        LocalAnimeMediaClient.DubTranscript transcript =
                new LocalAnimeMediaClient.DubTranscript(
                        relativePath,
                        request.sourceFingerprint(),
                        request.transcriptionConfigFingerprint(),
                        null,
                        null,
                        request.audioStreamIndex(),
                        request.language(),
                        request.engine(),
                        request.model(),
                        request.text(),
                        request.words().stream()
                                .map(word ->
                                        new LocalAnimeMediaClient.AlignedWord(
                                                word.wordIndex(),
                                                word.text(),
                                                word.startTimeSeconds(),
                                                word.endTimeSeconds(),
                                                word.confidence()
                                        )
                                )
                                .toList()
                );

        return persistenceService.saveFullEpisode(
                sourceContent.getId(),
                transcript
        );
    }

    public AnimeDubTranscriptSnapshot getOrCreateWindow(
            SourceContent sourceContent,
            double startTimeSeconds,
            double endTimeSeconds
    ) {
        validateSourceContent(sourceContent);
        validateWindow(startTimeSeconds, endTimeSeconds);

        Long sourceContentId = sourceContent.getId();
        Object lock = sourceLocks.computeIfAbsent(sourceContentId, ignored -> new Object());

        synchronized (lock) {
            String relativePath = relativePath(sourceContent.getUrl());
            LocalAnimeMediaClient.Inspection inspection = mediaClient.inspect(relativePath);

            double clampedStart = roundMillis(Math.max(0.0, startTimeSeconds));
            double clampedEnd = roundMillis(Math.min(
                    inspection.durationSeconds(),
                    endTimeSeconds
            ));
            validateWindow(clampedStart, clampedEnd);

            return getOrCreateWindowLocked(
                    sourceContent,
                    relativePath,
                    inspection,
                    clampedStart,
                    clampedEnd
            );
        }
    }

    public PreprocessResult preprocessEpisode(
            SourceContent sourceContent,
            double chunkSeconds,
            double overlapSeconds
    ) {
        validateSourceContent(sourceContent);
        validatePreprocessConfig(chunkSeconds, overlapSeconds);

        Long sourceContentId = sourceContent.getId();
        Object lock = sourceLocks.computeIfAbsent(sourceContentId, ignored -> new Object());

        synchronized (lock) {
            String relativePath = relativePath(sourceContent.getUrl());
            LocalAnimeMediaClient.Inspection inspection = mediaClient.inspect(relativePath);
            LocalAnimeMediaClient.DubTranscriptCacheKey cacheKey =
                    mediaClient.dubTranscriptCacheKey(relativePath);

            if (!inspection.sourceFingerprint().equals(cacheKey.sourceFingerprint())
                    || !inspection.transcriptionConfigFingerprint().equals(
                    cacheKey.transcriptionConfigFingerprint()
            )) {
                throw new IllegalStateException(
                        "Anime dub transcription identity changed between inspection and preprocessing"
                );
            }

            if (cacheKey.fullEpisodePreferred()) {
                AnimeDubTranscriptSnapshot cachedFullEpisode =
                        persistenceService
                                .findFullEpisode(
                                        sourceContentId,
                                        inspection.sourceFingerprint(),
                                        inspection.transcriptionConfigFingerprint()
                                )
                                .orElse(null);

                if (cachedFullEpisode != null) {
                    log.info(
                            "[ANIME-DUB-TRANSCRIPT] Full-episode cache hit. sourceContentId={}, provider={}, words={}, model={}",
                            sourceContentId,
                            cacheKey.provider(),
                            cachedFullEpisode.words().size(),
                            cachedFullEpisode.modelName()
                    );

                    return new PreprocessResult(
                            inspection.durationSeconds(),
                            inspection.durationSeconds(),
                            0.0,
                            1,
                            cachedFullEpisode
                    );
                }

                log.info(
                        "[ANIME-DUB-TRANSCRIPT] Starting one-request full-episode preprocessing. sourceContentId={}, durationSeconds={}, provider={}, modelConfig={}",
                        sourceContentId,
                        inspection.durationSeconds(),
                        cacheKey.provider(),
                        inspection.transcriptionConfigFingerprint()
                );

                LocalAnimeMediaClient.DubTranscript fullEpisode =
                        mediaClient.dubTranscriptFullEpisode(
                                relativePath,
                                null,
                                "en"
                        );

                validateFullEpisodeWorkerResponse(
                        sourceContent,
                        inspection,
                        fullEpisode
                );

                AnimeDubTranscriptSnapshot persistedFullEpisode =
                        persistenceService.saveFullEpisode(
                                sourceContentId,
                                fullEpisode
                        );

                log.info(
                        "[ANIME-DUB-TRANSCRIPT] One-request full-episode preprocessing complete. sourceContentId={}, provider={}, words={}, model={}",
                        sourceContentId,
                        cacheKey.provider(),
                        persistedFullEpisode.words().size(),
                        persistedFullEpisode.modelName()
                );

                return new PreprocessResult(
                        inspection.durationSeconds(),
                        inspection.durationSeconds(),
                        0.0,
                        1,
                        persistedFullEpisode
                );
            }

            List<TimeWindow> windows = preprocessWindows(
                    inspection.durationSeconds(),
                    chunkSeconds,
                    overlapSeconds
            );

            log.info(
                    "[ANIME-DUB-TRANSCRIPT] Starting chunked full-episode preprocessing. sourceContentId={}, durationSeconds={}, chunks={}, chunkSeconds={}, overlapSeconds={}, provider={}, modelConfig={}",
                    sourceContentId,
                    inspection.durationSeconds(),
                    windows.size(),
                    chunkSeconds,
                    overlapSeconds,
                    cacheKey.provider(),
                    inspection.transcriptionConfigFingerprint()
            );

            for (int index = 0; index < windows.size(); index++) {
                TimeWindow window = windows.get(index);
                log.info(
                        "[ANIME-DUB-TRANSCRIPT] Preprocessing chunk {}/{}. sourceContentId={}, window={}..{}",
                        index + 1,
                        windows.size(),
                        sourceContentId,
                        window.startTimeSeconds(),
                        window.endTimeSeconds()
                );

                getOrCreateWindowLocked(
                        sourceContent,
                        relativePath,
                        inspection,
                        window.startTimeSeconds(),
                        window.endTimeSeconds()
                );
            }

            AnimeDubTranscriptSnapshot complete = persistenceService
                    .findFullEpisode(
                            sourceContentId,
                            inspection.sourceFingerprint(),
                            inspection.transcriptionConfigFingerprint()
                    )
                    .or(() -> persistenceService.findCovering(
                            sourceContentId,
                            inspection.sourceFingerprint(),
                            inspection.transcriptionConfigFingerprint(),
                            0.0,
                            inspection.durationSeconds()
                    ))
                    .orElseThrow(() -> new IllegalStateException(
                            "Anime dub preprocessing finished its chunks but full episode coverage could not be reconstructed"
                    ));

            log.info(
                    "[ANIME-DUB-TRANSCRIPT] Full-episode preprocessing complete. sourceContentId={}, coverage={}..{}, chunks={}, words={}, model={}",
                    sourceContentId,
                    complete.windowStartTimeSeconds(),
                    complete.windowEndTimeSeconds(),
                    windows.size(),
                    complete.words().size(),
                    complete.modelName()
            );

            return new PreprocessResult(
                    inspection.durationSeconds(),
                    chunkSeconds,
                    overlapSeconds,
                    windows.size(),
                    complete
            );
        }
    }

    List<TimeWindow> bufferedPlaySourceWindows(
            List<CreativeScene> scenes,
            double episodeDurationSeconds
    ) {
        if (scenes == null || scenes.isEmpty()) {
            return List.of();
        }

        List<TimeWindow> expanded = scenes.stream()
                .filter(scene -> scene != null)
                .filter(scene -> "PLAY_SOURCE".equals(scene.type()))
                .filter(scene -> scene.sourceStartTimeSeconds() != null)
                .filter(scene -> scene.sourceEndTimeSeconds() != null)
                .filter(scene -> scene.sourceEndTimeSeconds() > scene.sourceStartTimeSeconds())
                .map(scene -> new TimeWindow(
                        roundMillis(Math.max(
                                0.0,
                                scene.sourceStartTimeSeconds() - TRANSCRIPTION_CONTEXT_SECONDS
                        )),
                        roundMillis(Math.min(
                                episodeDurationSeconds,
                                scene.sourceEndTimeSeconds() + TRANSCRIPTION_CONTEXT_SECONDS
                        ))
                ))
                .sorted(Comparator.comparingDouble(TimeWindow::startTimeSeconds))
                .toList();

        if (expanded.isEmpty()) {
            return List.of();
        }

        List<TimeWindow> merged = new ArrayList<>();
        TimeWindow current = expanded.get(0);

        for (int index = 1; index < expanded.size(); index++) {
            TimeWindow next = expanded.get(index);
            if (next.startTimeSeconds() <= current.endTimeSeconds() + RANGE_EPSILON_SECONDS) {
                current = new TimeWindow(
                        current.startTimeSeconds(),
                        Math.max(current.endTimeSeconds(), next.endTimeSeconds())
                );
            } else {
                merged.add(current);
                current = next;
            }
        }
        merged.add(current);

        return List.copyOf(merged);
    }

    List<TimeWindow> preprocessWindows(
            double episodeDurationSeconds,
            double chunkSeconds,
            double overlapSeconds
    ) {
        if (!Double.isFinite(episodeDurationSeconds) || episodeDurationSeconds <= 0.0) {
            throw new IllegalArgumentException("Episode duration must be positive for preprocessing");
        }

        validatePreprocessConfig(chunkSeconds, overlapSeconds);

        double duration = roundMillis(episodeDurationSeconds);
        double stride = chunkSeconds - overlapSeconds;
        List<TimeWindow> windows = new ArrayList<>();

        double start = 0.0;

        while (start < duration - RANGE_EPSILON_SECONDS) {
            double end = roundMillis(Math.min(duration, start + chunkSeconds));

            windows.add(new TimeWindow(
                    roundMillis(start),
                    end
            ));

            if (end >= duration - RANGE_EPSILON_SECONDS) {
                break;
            }

            start = roundMillis(start + stride);
        }

        return List.copyOf(windows);
    }

    private AnimeDubTranscriptSnapshot getOrCreateWindowLocked(
            SourceContent sourceContent,
            String relativePath,
            LocalAnimeMediaClient.Inspection inspection,
            double startTimeSeconds,
            double endTimeSeconds
    ) {
        var cached = persistenceService.findFullEpisode(
                sourceContent.getId(),
                inspection.sourceFingerprint()
        ).or(() -> persistenceService.findCovering(
                sourceContent.getId(),
                inspection.sourceFingerprint(),
                inspection.transcriptionConfigFingerprint(),
                startTimeSeconds,
                endTimeSeconds
        ));

        if (cached.isPresent()) {
            AnimeDubTranscriptSnapshot snapshot = cached.get();

            log.info(
                    "[ANIME-DUB-TRANSCRIPT] Window cache hit. sourceContentId={}, requested={}..{}, cached={}..{}, words={}, model={}",
                    sourceContent.getId(),
                    startTimeSeconds,
                    endTimeSeconds,
                    snapshot.windowStartTimeSeconds(),
                    snapshot.windowEndTimeSeconds(),
                    snapshot.words().size(),
                    snapshot.modelName()
            );

            return snapshot;
        }

        log.info(
                "[ANIME-DUB-TRANSCRIPT] Window cache miss. sourceContentId={}, window={}..{}, sourceFingerprint={}, configFingerprint={}",
                sourceContent.getId(),
                startTimeSeconds,
                endTimeSeconds,
                inspection.sourceFingerprint(),
                inspection.transcriptionConfigFingerprint()
        );

        LocalAnimeMediaClient.DubTranscript transcript = mediaClient.dubTranscriptWindow(
                relativePath,
                null,
                "en",
                startTimeSeconds,
                endTimeSeconds
        );

        validateWorkerResponse(
                sourceContent,
                inspection,
                transcript,
                startTimeSeconds,
                endTimeSeconds
        );

        AnimeDubTranscriptSnapshot persisted = persistenceService.saveWindow(
                sourceContent.getId(),
                transcript
        );

        log.info(
                "[ANIME-DUB-TRANSCRIPT] Cached WhisperX window. sourceContentId={}, window={}..{}, words={}, audioStream={}, model={}",
                sourceContent.getId(),
                persisted.windowStartTimeSeconds(),
                persisted.windowEndTimeSeconds(),
                persisted.words().size(),
                persisted.audioStreamIndex(),
                persisted.modelName()
        );

        return persisted;
    }

    private void validateFullEpisodeWorkerResponse(
            SourceContent sourceContent,
            LocalAnimeMediaClient.Inspection inspection,
            LocalAnimeMediaClient.DubTranscript transcript
    ) {
        if (!inspection.sourceFingerprint().equals(transcript.sourceFingerprint())) {
            throw new IllegalStateException(
                    "Anime source changed while full-episode transcription was running; retry transcription"
            );
        }

        if (!inspection.transcriptionConfigFingerprint()
                .equals(transcript.transcriptionConfigFingerprint())) {
            throw new IllegalStateException(
                    "Transcription configuration changed while full-episode transcription was running; retry transcription"
            );
        }

        if (transcript.windowStartTimeSeconds() != null
                || transcript.windowEndTimeSeconds() != null) {
            throw new IllegalStateException(
                    "Full-episode transcription response unexpectedly contained window bounds"
            );
        }

        if (transcript.words() == null || transcript.words().isEmpty()) {
            throw new IllegalStateException(
                    "Full-episode transcription returned no aligned words for source content "
                            + sourceContent.getId()
            );
        }
    }

    private void validateWorkerResponse(
            SourceContent sourceContent,
            LocalAnimeMediaClient.Inspection inspection,
            LocalAnimeMediaClient.DubTranscript transcript,
            double requestedStart,
            double requestedEnd
    ) {
        if (!inspection.sourceFingerprint().equals(transcript.sourceFingerprint())) {
            throw new IllegalStateException(
                    "Anime source changed while WhisperX transcription was running; retry transcription"
            );
        }

        if (!inspection.transcriptionConfigFingerprint()
                .equals(transcript.transcriptionConfigFingerprint())) {
            throw new IllegalStateException(
                    "WhisperX configuration changed while transcription was running; retry transcription"
            );
        }

        if (transcript.windowStartTimeSeconds() == null
                || transcript.windowEndTimeSeconds() == null
                || transcript.windowStartTimeSeconds() > requestedStart + RANGE_EPSILON_SECONDS
                || transcript.windowEndTimeSeconds() < requestedEnd - RANGE_EPSILON_SECONDS) {
            throw new IllegalStateException(
                    "WhisperX response does not cover the requested anime source window"
            );
        }

        if (transcript.words() == null) {
            throw new IllegalStateException(
                    "WhisperX response omitted its aligned word list for source content "
                            + sourceContent.getId()
            );
        }
    }

    private void validateSourceContent(SourceContent sourceContent) {
        if (sourceContent == null || sourceContent.getId() == null) {
            throw new IllegalArgumentException(
                    "Persisted source content is required"
            );
        }

        if (sourceContent.getUrl() == null
                || !sourceContent.getUrl().startsWith(LOCAL_MEDIA_PREFIX)) {
            throw new IllegalArgumentException(
                    "WhisperX dub transcription currently requires local-media source content"
            );
        }
    }

    private void validateWindow(
            double startTimeSeconds,
            double endTimeSeconds
    ) {
        if (!Double.isFinite(startTimeSeconds)
                || !Double.isFinite(endTimeSeconds)
                || startTimeSeconds < 0
                || endTimeSeconds <= startTimeSeconds) {
            throw new IllegalArgumentException(
                    "Anime dub transcript window must have a non-negative start and end after start"
            );
        }
    }

    private void validatePreprocessConfig(
            double chunkSeconds,
            double overlapSeconds
    ) {
        if (!Double.isFinite(chunkSeconds)
                || chunkSeconds < MIN_PREPROCESS_CHUNK_SECONDS
                || chunkSeconds > MAX_PREPROCESS_CHUNK_SECONDS) {
            throw new IllegalArgumentException(
                    "Anime dub preprocessing chunkSeconds must be between 15 and 300 seconds"
            );
        }

        if (!Double.isFinite(overlapSeconds)
                || overlapSeconds < 0.0
                || overlapSeconds >= chunkSeconds) {
            throw new IllegalArgumentException(
                    "Anime dub preprocessing overlapSeconds must be non-negative and smaller than chunkSeconds"
            );
        }
    }

    private String relativePath(String sourceUrl) {
        String encoded = sourceUrl.substring(LOCAL_MEDIA_PREFIX.length());
        String decoded = URLDecoder.decode(
                encoded,
                StandardCharsets.UTF_8
        );

        if (decoded.isBlank()) {
            throw new IllegalArgumentException(
                    "Local anime source URL does not contain a relative path"
            );
        }

        return decoded.replace('\\', '/');
    }

    private double roundMillis(double value) {
        if (!Double.isFinite(value)) {
            return value;
        }

        return Math.round(value * 1000.0) / 1000.0;
    }

    public record PreprocessResult(
            double episodeDurationSeconds,
            double chunkSeconds,
            double overlapSeconds,
            int totalChunks,
            AnimeDubTranscriptSnapshot transcript
    ) {
    }

    record TimeWindow(
            double startTimeSeconds,
            double endTimeSeconds
    ) {
    }
}