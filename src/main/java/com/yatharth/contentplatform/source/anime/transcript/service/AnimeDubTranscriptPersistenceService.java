package com.yatharth.contentplatform.source.anime.transcript.service;

import com.yatharth.contentplatform.content.moment.render.SourceDialogueWord;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.anime.LocalAnimeMediaClient;
import com.yatharth.contentplatform.source.anime.transcript.entity.AnimeDubTranscript;
import com.yatharth.contentplatform.source.anime.transcript.entity.AnimeDubTranscriptWord;
import com.yatharth.contentplatform.source.anime.transcript.repository.AnimeDubTranscriptRepository;
import com.yatharth.contentplatform.source.anime.transcript.repository.AnimeDubTranscriptWordRepository;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Locale;
import java.util.Optional;

@Service
@RequiredArgsConstructor
public class AnimeDubTranscriptPersistenceService {

    private static final double COVERAGE_EPSILON_SECONDS = 0.001;
    private static final double DUPLICATE_SCAN_BACK_SECONDS = 1.0;
    private static final double DUPLICATE_EXACT_TIME_TOLERANCE_SECONDS = 0.15;

    private final AnimeDubTranscriptRepository transcriptRepository;
    private final AnimeDubTranscriptWordRepository wordRepository;
    private final SourceContentRepository sourceContentRepository;

    @Transactional(readOnly = true)
    public Optional<AnimeDubTranscriptSnapshot> findCovering(
            Long sourceContentId,
            String sourceFingerprint,
            String configFingerprint,
            double requestedStartTimeSeconds,
            double requestedEndTimeSeconds
    ) {
        List<AnimeDubTranscript> transcripts = transcriptRepository
                .findBySourceContentIdAndSourceFingerprintAndConfigFingerprint(
                        sourceContentId,
                        sourceFingerprint,
                        configFingerprint
                );

        Optional<AnimeDubTranscriptSnapshot> single = transcripts.stream()
                .filter(transcript -> covers(
                        transcript,
                        requestedStartTimeSeconds,
                        requestedEndTimeSeconds
                ))
                .sorted(Comparator.comparingDouble(this::coverageSpanSeconds))
                .map(this::toSnapshotIfComplete)
                .flatMap(Optional::stream)
                .findFirst();

        if (single.isPresent()) {
            return single;
        }

        List<AnimeDubTranscriptSnapshot> completeWindows = transcripts.stream()
                .filter(transcript -> transcript.getWindowStartTimeSeconds() != null)
                .filter(transcript -> transcript.getWindowEndTimeSeconds() != null)
                .sorted(
                        Comparator.comparingDouble(
                                AnimeDubTranscript::getWindowStartTimeSeconds
                        )
                )
                .map(this::toSnapshotIfComplete)
                .flatMap(Optional::stream)
                .toList();

        return combineCoveringSnapshots(
                completeWindows,
                requestedStartTimeSeconds,
                requestedEndTimeSeconds
        );
    }

    @Transactional(readOnly = true)
    public Optional<AnimeDubTranscriptSnapshot> findBestFullCoverageForEngine(
            Long sourceContentId,
            String sourceFingerprint,
            double episodeDurationSeconds,
            String requiredEngine
    ) {
        if (sourceContentId == null
                || sourceFingerprint == null
                || sourceFingerprint.isBlank()
                || !Double.isFinite(episodeDurationSeconds)
                || episodeDurationSeconds <= 0.0
                || requiredEngine == null
                || requiredEngine.isBlank()) {
            throw new IllegalArgumentException(
                    "Source identity, positive duration and required engine are required"
            );
        }

        List<AnimeDubTranscript> matchingTranscripts = transcriptRepository
                .findBySourceContentIdAndSourceFingerprint(
                        sourceContentId,
                        sourceFingerprint
                )
                .stream()
                .filter(transcript ->
                        requiredEngine.equalsIgnoreCase(
                                transcript.getEngine()
                        )
                )
                .toList();

        Optional<AnimeDubTranscriptSnapshot> exactFullEpisode =
                matchingTranscripts.stream()
                        .filter(transcript ->
                                transcript.getWindowStartTimeSeconds() == null
                                        && transcript.getWindowEndTimeSeconds() == null
                        )
                        .sorted(
                                Comparator.comparing(
                                        AnimeDubTranscript::getUpdatedAt,
                                        Comparator.nullsLast(
                                                Comparator.reverseOrder()
                                        )
                                )
                        )
                        .map(this::toSnapshotIfComplete)
                        .flatMap(Optional::stream)
                        .findFirst();

        if (exactFullEpisode.isPresent()) {
            return exactFullEpisode;
        }

        return matchingTranscripts.stream()
                .map(AnimeDubTranscript::getConfigFingerprint)
                .filter(config -> config != null && !config.isBlank())
                .distinct()
                .map(config -> findCovering(
                        sourceContentId,
                        sourceFingerprint,
                        config,
                        0.0,
                        episodeDurationSeconds
                ))
                .flatMap(Optional::stream)
                .filter(snapshot ->
                        requiredEngine.equalsIgnoreCase(
                                snapshot.engine()
                        )
                )
                .max(Comparator.comparingInt(
                        snapshot -> snapshot.words().size()
                ));
    }

    @Transactional(readOnly = true)
    public Optional<AnimeDubTranscriptSnapshot> findBestFullCoverage(
            Long sourceContentId,
            String sourceFingerprint,
            double episodeDurationSeconds
    ) {
        if (sourceContentId == null
                || sourceFingerprint == null
                || sourceFingerprint.isBlank()
                || !Double.isFinite(episodeDurationSeconds)
                || episodeDurationSeconds <= 0.0) {
            throw new IllegalArgumentException(
                    "Source identity and positive duration are required"
            );
        }

        List<AnimeDubTranscript> transcripts = transcriptRepository
                .findBySourceContentIdAndSourceFingerprint(
                        sourceContentId,
                        sourceFingerprint
                );

        Optional<AnimeDubTranscriptSnapshot> exactFullEpisode = transcripts.stream()
                .filter(transcript ->
                        transcript.getWindowStartTimeSeconds() == null
                                && transcript.getWindowEndTimeSeconds() == null
                )
                .sorted(
                        Comparator.comparing(
                                AnimeDubTranscript::getUpdatedAt,
                                Comparator.nullsLast(
                                        Comparator.reverseOrder()
                                )
                        )
                )
                .map(this::toSnapshotIfComplete)
                .flatMap(Optional::stream)
                .findFirst();

        if (exactFullEpisode.isPresent()) {
            return exactFullEpisode;
        }

        return transcripts.stream()
                .map(AnimeDubTranscript::getConfigFingerprint)
                .filter(config -> config != null && !config.isBlank())
                .distinct()
                .map(config -> findCovering(
                        sourceContentId,
                        sourceFingerprint,
                        config,
                        0.0,
                        episodeDurationSeconds
                ))
                .flatMap(Optional::stream)
                .max(Comparator.comparingInt(
                        snapshot -> snapshot.words().size()
                ));
    }

    @Transactional(readOnly = true)
    public Optional<AnimeDubTranscriptSnapshot> findFullEpisode(
            Long sourceContentId,
            String sourceFingerprint
    ) {
        return transcriptRepository
                .findBySourceContentIdAndSourceFingerprint(
                        sourceContentId,
                        sourceFingerprint
                )
                .stream()
                .filter(transcript ->
                        transcript.getWindowStartTimeSeconds() == null
                                && transcript.getWindowEndTimeSeconds() == null
                )
                .sorted(
                        Comparator.comparing(
                                AnimeDubTranscript::getUpdatedAt,
                                Comparator.nullsLast(
                                        Comparator.reverseOrder()
                                )
                        )
                )
                .map(this::toSnapshotIfComplete)
                .flatMap(Optional::stream)
                .findFirst();
    }

    @Transactional(readOnly = true)
    public Optional<AnimeDubTranscriptSnapshot> findFullEpisode(
            Long sourceContentId,
            String sourceFingerprint,
            String configFingerprint
    ) {
        return transcriptRepository
                .findBySourceContentIdAndSourceFingerprintAndConfigFingerprint(
                        sourceContentId,
                        sourceFingerprint,
                        configFingerprint
                )
                .stream()
                .filter(transcript ->
                        transcript.getWindowStartTimeSeconds() == null
                                && transcript.getWindowEndTimeSeconds() == null
                )
                .sorted(
                        Comparator.comparing(
                                AnimeDubTranscript::getUpdatedAt,
                                Comparator.nullsLast(
                                        Comparator.reverseOrder()
                                )
                        )
                )
                .map(this::toSnapshotIfComplete)
                .flatMap(Optional::stream)
                .findFirst();
    }

    @Transactional
    public AnimeDubTranscriptSnapshot saveFullEpisode(
            Long sourceContentId,
            LocalAnimeMediaClient.DubTranscript response
    ) {
        if (response.windowStartTimeSeconds() != null
                || response.windowEndTimeSeconds() != null) {
            throw new IllegalArgumentException(
                    "Full-episode anime dub transcript import must not include window bounds"
            );
        }

        Optional<AnimeDubTranscriptSnapshot> existing =
                transcriptRepository
                        .findBySourceContentIdAndSourceFingerprintAndConfigFingerprint(
                                sourceContentId,
                                response.sourceFingerprint(),
                                response.transcriptionConfigFingerprint()
                        )
                        .stream()
                        .filter(transcript ->
                                transcript.getWindowStartTimeSeconds() == null
                                        && transcript.getWindowEndTimeSeconds() == null
                        )
                        .map(this::toSnapshotIfComplete)
                        .flatMap(Optional::stream)
                        .findFirst();

        if (existing.isPresent()) {
            return existing.get();
        }

        SourceContent sourceContent = sourceContentRepository
                .findById(sourceContentId)
                .orElseThrow(() -> new ResourceNotFoundException(
                        "Source content not found with id: " + sourceContentId
                ));

        AnimeDubTranscript transcript = new AnimeDubTranscript();
        transcript.setSourceContent(sourceContent);
        transcript.setSourceFingerprint(response.sourceFingerprint());
        transcript.setConfigFingerprint(
                response.transcriptionConfigFingerprint()
        );
        transcript.setWindowStartTimeSeconds(null);
        transcript.setWindowEndTimeSeconds(null);
        transcript.setAudioStreamIndex(response.audioStreamIndex());
        transcript.setLanguage(response.language());
        transcript.setEngine(response.engine());
        transcript.setModelName(response.model());
        transcript.setTranscriptText(response.text());
        transcript.setWordCount(response.words().size());

        transcript = transcriptRepository.save(transcript);

        List<AnimeDubTranscriptWord> entities =
                new ArrayList<>(response.words().size());

        for (LocalAnimeMediaClient.AlignedWord word : response.words()) {
            AnimeDubTranscriptWord entity =
                    new AnimeDubTranscriptWord();

            entity.setTranscript(transcript);
            entity.setWordIndex(word.wordIndex());
            entity.setText(word.text());
            entity.setStartTimeSeconds(word.startTimeSeconds());
            entity.setEndTimeSeconds(word.endTimeSeconds());
            entity.setConfidence(word.confidence());

            entities.add(entity);
        }

        if (!entities.isEmpty()) {
            wordRepository.saveAll(entities);
        }

        return toSnapshot(transcript, entities);
    }

    @Transactional
    public AnimeDubTranscriptSnapshot saveWindow(
            Long sourceContentId,
            LocalAnimeMediaClient.DubTranscript response
    ) {
        if (response.windowStartTimeSeconds() == null
                || response.windowEndTimeSeconds() == null
                || response.windowEndTimeSeconds()
                <= response.windowStartTimeSeconds()) {
            throw new IllegalArgumentException(
                    "Selective anime dub transcript requires a valid persisted window"
            );
        }

        SourceContent sourceContent = sourceContentRepository
                .findById(sourceContentId)
                .orElseThrow(() -> new ResourceNotFoundException(
                        "Source content not found with id: " + sourceContentId
                ));

        AnimeDubTranscript transcript = new AnimeDubTranscript();
        transcript.setSourceContent(sourceContent);
        transcript.setSourceFingerprint(response.sourceFingerprint());
        transcript.setConfigFingerprint(
                response.transcriptionConfigFingerprint()
        );
        transcript.setWindowStartTimeSeconds(
                response.windowStartTimeSeconds()
        );
        transcript.setWindowEndTimeSeconds(
                response.windowEndTimeSeconds()
        );
        transcript.setAudioStreamIndex(response.audioStreamIndex());
        transcript.setLanguage(response.language());
        transcript.setEngine(response.engine());
        transcript.setModelName(response.model());
        transcript.setTranscriptText(response.text());
        transcript.setWordCount(response.words().size());

        transcript = transcriptRepository.save(transcript);

        List<AnimeDubTranscriptWord> entities =
                new ArrayList<>(response.words().size());

        for (LocalAnimeMediaClient.AlignedWord word : response.words()) {
            AnimeDubTranscriptWord entity =
                    new AnimeDubTranscriptWord();

            entity.setTranscript(transcript);
            entity.setWordIndex(word.wordIndex());
            entity.setText(word.text());
            entity.setStartTimeSeconds(word.startTimeSeconds());
            entity.setEndTimeSeconds(word.endTimeSeconds());
            entity.setConfidence(word.confidence());

            entities.add(entity);
        }

        if (!entities.isEmpty()) {
            wordRepository.saveAll(entities);
        }

        return toSnapshot(
                transcript,
                entities
        );
    }

    Optional<AnimeDubTranscriptSnapshot> combineCoveringSnapshots(
            List<AnimeDubTranscriptSnapshot> snapshots,
            double requestedStartTimeSeconds,
            double requestedEndTimeSeconds
    ) {
        if (snapshots == null || snapshots.isEmpty()) {
            return Optional.empty();
        }

        List<AnimeDubTranscriptSnapshot> ordered = snapshots.stream()
                .filter(
                        snapshot ->
                                snapshot.windowStartTimeSeconds() != null
                )
                .filter(
                        snapshot ->
                                snapshot.windowEndTimeSeconds() != null
                )
                .sorted(
                        Comparator.comparingDouble(
                                AnimeDubTranscriptSnapshot::windowStartTimeSeconds
                        )
                )
                .toList();

        if (ordered.isEmpty()) {
            return Optional.empty();
        }

        List<AnimeDubTranscriptSnapshot> selected =
                new ArrayList<>();

        AnimeDubTranscriptSnapshot identityReference = null;
        double coveredUntil = requestedStartTimeSeconds;

        for (AnimeDubTranscriptSnapshot snapshot : ordered) {
            if (snapshot.windowEndTimeSeconds()
                    < requestedStartTimeSeconds
                    - COVERAGE_EPSILON_SECONDS) {
                continue;
            }

            if (snapshot.windowStartTimeSeconds()
                    > coveredUntil
                    + COVERAGE_EPSILON_SECONDS) {
                break;
            }

            if (identityReference == null) {
                identityReference = snapshot;
            }

            if (!sameTranscriptIdentity(
                    identityReference,
                    snapshot
            )) {
                continue;
            }

            selected.add(snapshot);

            coveredUntil = Math.max(
                    coveredUntil,
                    snapshot.windowEndTimeSeconds()
            );

            if (coveredUntil
                    >= requestedEndTimeSeconds
                    - COVERAGE_EPSILON_SECONDS) {
                break;
            }
        }

        if (selected.isEmpty()
                || selected.get(0).windowStartTimeSeconds()
                > requestedStartTimeSeconds
                + COVERAGE_EPSILON_SECONDS
                || coveredUntil
                < requestedEndTimeSeconds
                - COVERAGE_EPSILON_SECONDS) {
            return Optional.empty();
        }

        AnimeDubTranscriptSnapshot first = selected.get(0);

        double combinedStart = selected.stream()
                .map(
                        AnimeDubTranscriptSnapshot::windowStartTimeSeconds
                )
                .min(Double::compareTo)
                .orElse(requestedStartTimeSeconds);

        double combinedEnd = selected.stream()
                .map(
                        AnimeDubTranscriptSnapshot::windowEndTimeSeconds
                )
                .max(Double::compareTo)
                .orElse(requestedEndTimeSeconds);

        List<SourceDialogueWord> mergedWords = mergeWords(
                selected.stream()
                        .flatMap(
                                snapshot ->
                                        snapshot.words().stream()
                        )
                        .sorted(
                                Comparator
                                        .comparingDouble(
                                                SourceDialogueWord::startTimeSeconds
                                        )
                                        .thenComparingDouble(
                                                SourceDialogueWord::endTimeSeconds
                                        )
                                        .thenComparing(
                                                SourceDialogueWord::text
                                        )
                        )
                        .toList()
        );

        String transcriptText = mergedWords.stream()
                .map(SourceDialogueWord::text)
                .reduce(
                        (left, right) ->
                                left + " " + right
                )
                .orElse("");

        return Optional.of(
                new AnimeDubTranscriptSnapshot(
                        first.sourceContentId(),
                        first.sourceFingerprint(),
                        first.configFingerprint(),
                        combinedStart,
                        combinedEnd,
                        first.audioStreamIndex(),
                        first.language(),
                        first.engine(),
                        first.modelName(),
                        transcriptText,
                        mergedWords
                )
        );
    }

    private List<SourceDialogueWord> mergeWords(
            List<SourceDialogueWord> words
    ) {
        List<SourceDialogueWord> merged =
                new ArrayList<>();

        for (SourceDialogueWord candidate : words) {
            int duplicateIndex = findDuplicateIndex(
                    merged,
                    candidate
            );

            if (duplicateIndex >= 0) {
                SourceDialogueWord existing =
                        merged.get(duplicateIndex);

                if (confidence(candidate)
                        > confidence(existing)) {
                    merged.set(
                            duplicateIndex,
                            candidate
                    );
                }
            } else {
                merged.add(candidate);
            }
        }

        merged.sort(
                Comparator
                        .comparingDouble(
                                SourceDialogueWord::startTimeSeconds
                        )
                        .thenComparingDouble(
                                SourceDialogueWord::endTimeSeconds
                        )
        );

        List<SourceDialogueWord> reindexed =
                new ArrayList<>(merged.size());

        for (int index = 0; index < merged.size(); index++) {
            SourceDialogueWord word = merged.get(index);

            reindexed.add(
                    new SourceDialogueWord(
                            index,
                            word.text(),
                            word.startTimeSeconds(),
                            word.endTimeSeconds(),
                            word.confidence()
                    )
            );
        }

        return List.copyOf(reindexed);
    }

    private int findDuplicateIndex(
            List<SourceDialogueWord> merged,
            SourceDialogueWord candidate
    ) {
        String candidateText =
                normalizeWord(candidate.text());

        for (int index = merged.size() - 1;
             index >= 0;
             index--) {

            SourceDialogueWord existing =
                    merged.get(index);

            if (candidate.startTimeSeconds()
                    - existing.endTimeSeconds()
                    > DUPLICATE_SCAN_BACK_SECONDS) {
                break;
            }

            if (!normalizeWord(existing.text())
                    .equals(candidateText)) {
                continue;
            }

            double overlap = Math.min(
                    existing.endTimeSeconds(),
                    candidate.endTimeSeconds()
            ) - Math.max(
                    existing.startTimeSeconds(),
                    candidate.startTimeSeconds()
            );

            double shorterDuration = Math.min(
                    existing.endTimeSeconds()
                            - existing.startTimeSeconds(),
                    candidate.endTimeSeconds()
                            - candidate.startTimeSeconds()
            );

            boolean substantiallyOverlaps =
                    shorterDuration > 0.0
                            && overlap
                            >= shorterDuration * 0.5;

            boolean nearlyIdenticalTiming =
                    Math.abs(
                            existing.startTimeSeconds()
                                    - candidate.startTimeSeconds()
                    )
                            <= DUPLICATE_EXACT_TIME_TOLERANCE_SECONDS
                            && Math.abs(
                            existing.endTimeSeconds()
                                    - candidate.endTimeSeconds()
                    )
                            <= DUPLICATE_EXACT_TIME_TOLERANCE_SECONDS;

            if (substantiallyOverlaps
                    || nearlyIdenticalTiming) {
                return index;
            }
        }

        return -1;
    }

    private boolean sameTranscriptIdentity(
            AnimeDubTranscriptSnapshot left,
            AnimeDubTranscriptSnapshot right
    ) {
        return left.sourceContentId()
                .equals(right.sourceContentId())
                && left.sourceFingerprint()
                .equals(right.sourceFingerprint())
                && left.configFingerprint()
                .equals(right.configFingerprint())
                && left.audioStreamIndex()
                .equals(right.audioStreamIndex())
                && left.language()
                .equals(right.language())
                && left.engine()
                .equals(right.engine())
                && left.modelName()
                .equals(right.modelName());
    }

    private String normalizeWord(String value) {
        if (value == null) {
            return "";
        }

        return value
                .trim()
                .toLowerCase(Locale.ROOT)
                .replaceAll(
                        "^[^\\p{L}\\p{N}']+|[^\\p{L}\\p{N}']+$",
                        ""
                );
    }

    private double confidence(
            SourceDialogueWord word
    ) {
        return word.confidence() == null
                ? -1.0
                : word.confidence();
    }

    private boolean covers(
            AnimeDubTranscript transcript,
            double requestedStartTimeSeconds,
            double requestedEndTimeSeconds
    ) {
        /*
         * V16 full-episode rows have null window bounds.
         * If such a completed row exists, it remains valid
         * coverage and can be reused.
         */
        if (transcript.getWindowStartTimeSeconds() == null
                && transcript.getWindowEndTimeSeconds() == null) {
            return true;
        }

        if (transcript.getWindowStartTimeSeconds() == null
                || transcript.getWindowEndTimeSeconds() == null) {
            return false;
        }

        return transcript.getWindowStartTimeSeconds()
                <= requestedStartTimeSeconds
                + COVERAGE_EPSILON_SECONDS
                && transcript.getWindowEndTimeSeconds()
                >= requestedEndTimeSeconds
                - COVERAGE_EPSILON_SECONDS;
    }

    private double coverageSpanSeconds(
            AnimeDubTranscript transcript
    ) {
        if (transcript.getWindowStartTimeSeconds() == null
                || transcript.getWindowEndTimeSeconds() == null) {
            return Double.MAX_VALUE;
        }

        return transcript.getWindowEndTimeSeconds()
                - transcript.getWindowStartTimeSeconds();
    }

    private Optional<AnimeDubTranscriptSnapshot>
    toSnapshotIfComplete(
            AnimeDubTranscript transcript
    ) {
        List<AnimeDubTranscriptWord> words =
                wordRepository
                        .findByTranscriptIdOrderByWordIndexAsc(
                                transcript.getId()
                        );

        if (words.size() != transcript.getWordCount()) {
            return Optional.empty();
        }

        return Optional.of(
                toSnapshot(
                        transcript,
                        words
                )
        );
    }

    private AnimeDubTranscriptSnapshot toSnapshot(
            AnimeDubTranscript transcript,
            List<AnimeDubTranscriptWord> words
    ) {
        List<SourceDialogueWord> dialogueWords =
                words.stream()
                        .map(
                                word ->
                                        new SourceDialogueWord(
                                                word.getWordIndex(),
                                                word.getText(),
                                                word.getStartTimeSeconds(),
                                                word.getEndTimeSeconds(),
                                                word.getConfidence()
                                        )
                        )
                        .toList();

        return new AnimeDubTranscriptSnapshot(
                transcript.getSourceContent().getId(),
                transcript.getSourceFingerprint(),
                transcript.getConfigFingerprint(),
                transcript.getWindowStartTimeSeconds(),
                transcript.getWindowEndTimeSeconds(),
                transcript.getAudioStreamIndex(),
                transcript.getLanguage(),
                transcript.getEngine(),
                transcript.getModelName(),
                transcript.getTranscriptText(),
                dialogueWords
        );
    }
}