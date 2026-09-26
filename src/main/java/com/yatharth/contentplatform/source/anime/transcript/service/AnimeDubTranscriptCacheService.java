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

    private AnimeDubTranscriptSnapshot getOrCreateWindowLocked(
            SourceContent sourceContent,
            String relativePath,
            LocalAnimeMediaClient.Inspection inspection,
            double startTimeSeconds,
            double endTimeSeconds
    ) {
        var cached = persistenceService.findCovering(
                sourceContent.getId(),
                inspection.sourceFingerprint(),
                inspection.transcriptionConfigFingerprint(),
                startTimeSeconds,
                endTimeSeconds
        );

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
            throw new IllegalArgumentException("Persisted source content is required");
        }

        if (sourceContent.getUrl() == null
                || !sourceContent.getUrl().startsWith(LOCAL_MEDIA_PREFIX)) {
            throw new IllegalArgumentException(
                    "WhisperX dub transcription currently requires local-media source content"
            );
        }
    }

    private void validateWindow(double startTimeSeconds, double endTimeSeconds) {
        if (!Double.isFinite(startTimeSeconds)
                || !Double.isFinite(endTimeSeconds)
                || startTimeSeconds < 0
                || endTimeSeconds <= startTimeSeconds) {
            throw new IllegalArgumentException(
                    "Anime dub transcript window must have a non-negative start and end after start"
            );
        }
    }

    private String relativePath(String sourceUrl) {
        String encoded = sourceUrl.substring(LOCAL_MEDIA_PREFIX.length());
        String decoded = URLDecoder.decode(encoded, StandardCharsets.UTF_8);
        if (decoded.isBlank()) {
            throw new IllegalArgumentException("Local anime source URL does not contain a relative path");
        }
        return decoded.replace('\\', '/');
    }

    private double roundMillis(double value) {
        if (!Double.isFinite(value)) {
            return value;
        }
        return Math.round(value * 1000.0) / 1000.0;
    }

    record TimeWindow(
            double startTimeSeconds,
            double endTimeSeconds
    ) {
    }
}
