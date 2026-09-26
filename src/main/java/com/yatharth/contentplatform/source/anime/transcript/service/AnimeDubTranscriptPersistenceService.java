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
import java.util.Optional;

@Service
@RequiredArgsConstructor
public class AnimeDubTranscriptPersistenceService {

    private static final double COVERAGE_EPSILON_SECONDS = 0.001;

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
        return transcriptRepository
                .findBySourceContentIdAndSourceFingerprintAndConfigFingerprint(
                        sourceContentId,
                        sourceFingerprint,
                        configFingerprint
                )
                .stream()
                .filter(transcript -> covers(
                        transcript,
                        requestedStartTimeSeconds,
                        requestedEndTimeSeconds
                ))
                .sorted(Comparator.comparingDouble(this::coverageSpanSeconds))
                .map(this::toSnapshotIfComplete)
                .flatMap(Optional::stream)
                .findFirst();
    }

    @Transactional
    public AnimeDubTranscriptSnapshot saveWindow(
            Long sourceContentId,
            LocalAnimeMediaClient.DubTranscript response
    ) {
        if (response.windowStartTimeSeconds() == null
                || response.windowEndTimeSeconds() == null
                || response.windowEndTimeSeconds() <= response.windowStartTimeSeconds()) {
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
        transcript.setConfigFingerprint(response.transcriptionConfigFingerprint());
        transcript.setWindowStartTimeSeconds(response.windowStartTimeSeconds());
        transcript.setWindowEndTimeSeconds(response.windowEndTimeSeconds());
        transcript.setAudioStreamIndex(response.audioStreamIndex());
        transcript.setLanguage(response.language());
        transcript.setEngine(response.engine());
        transcript.setModelName(response.model());
        transcript.setTranscriptText(response.text());
        transcript.setWordCount(response.words().size());

        transcript = transcriptRepository.save(transcript);

        List<AnimeDubTranscriptWord> entities = new ArrayList<>(response.words().size());
        for (LocalAnimeMediaClient.AlignedWord word : response.words()) {
            AnimeDubTranscriptWord entity = new AnimeDubTranscriptWord();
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

    private boolean covers(
            AnimeDubTranscript transcript,
            double requestedStartTimeSeconds,
            double requestedEndTimeSeconds
    ) {
        // V16 full-episode rows have null window bounds. If such a completed
        // row exists, it remains valid coverage and can be reused.
        if (transcript.getWindowStartTimeSeconds() == null
                && transcript.getWindowEndTimeSeconds() == null) {
            return true;
        }

        if (transcript.getWindowStartTimeSeconds() == null
                || transcript.getWindowEndTimeSeconds() == null) {
            return false;
        }

        return transcript.getWindowStartTimeSeconds()
                <= requestedStartTimeSeconds + COVERAGE_EPSILON_SECONDS
                && transcript.getWindowEndTimeSeconds()
                >= requestedEndTimeSeconds - COVERAGE_EPSILON_SECONDS;
    }

    private double coverageSpanSeconds(AnimeDubTranscript transcript) {
        if (transcript.getWindowStartTimeSeconds() == null
                || transcript.getWindowEndTimeSeconds() == null) {
            return Double.MAX_VALUE;
        }
        return transcript.getWindowEndTimeSeconds()
                - transcript.getWindowStartTimeSeconds();
    }

    private Optional<AnimeDubTranscriptSnapshot> toSnapshotIfComplete(
            AnimeDubTranscript transcript
    ) {
        List<AnimeDubTranscriptWord> words = wordRepository
                .findByTranscriptIdOrderByWordIndexAsc(transcript.getId());

        if (words.size() != transcript.getWordCount()) {
            return Optional.empty();
        }

        return Optional.of(toSnapshot(transcript, words));
    }

    private AnimeDubTranscriptSnapshot toSnapshot(
            AnimeDubTranscript transcript,
            List<AnimeDubTranscriptWord> words
    ) {
        List<SourceDialogueWord> dialogueWords = words.stream()
                .map(word -> new SourceDialogueWord(
                        word.getWordIndex(),
                        word.getText(),
                        word.getStartTimeSeconds(),
                        word.getEndTimeSeconds(),
                        word.getConfidence()
                ))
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
