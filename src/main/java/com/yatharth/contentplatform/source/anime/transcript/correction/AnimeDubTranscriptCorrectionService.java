package com.yatharth.contentplatform.source.anime.transcript.correction;

import com.yatharth.contentplatform.content.moment.render.SourceDialogueWord;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.anime.LocalAnimeMediaClient;
import com.yatharth.contentplatform.source.anime.intelligence.AnimeEpisodeIntelligenceProperties;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptPersistenceService;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptSnapshot;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.util.HashSet;
import java.util.List;
import java.util.Objects;
import java.util.Set;

@Service
@RequiredArgsConstructor
@Slf4j
public class AnimeDubTranscriptCorrectionService {

    private static final String LOCAL_MEDIA_PREFIX = "local-media:///";
    private static final int MAX_CORRECTED_TEXT_LENGTH = 500;

    private final AnimeDubTranscriptWordCorrectionRepository correctionRepository;
    private final AnimeDubTranscriptPersistenceService transcriptPersistenceService;
    private final SourceContentRepository sourceContentRepository;
    private final LocalAnimeMediaClient mediaClient;
    private final AnimeEpisodeIntelligenceProperties intelligenceProperties;

    @Transactional
    public AnimeDubTranscriptCorrectionResponse submit(
            Long sourceContentId,
            AnimeDubTranscriptCorrectionSubmission submission
    ) {
        if (submission == null) {
            throw new IllegalArgumentException(
                    "Transcript correction submission is required"
            );
        }

        SourceContent sourceContent = sourceContentRepository
                .findById(sourceContentId)
                .orElseThrow(() -> new ResourceNotFoundException(
                        "Source content not found with id: " + sourceContentId
                ));

        validateLocalSource(sourceContent);

        LocalAnimeMediaClient.Inspection inspection = mediaClient.inspect(
                relativePath(sourceContent.getUrl())
        );

        requireExact(
                submission.sourceFingerprint(),
                inspection.sourceFingerprint(),
                "sourceFingerprint"
        );
        requireExact(
                submission.configFingerprint(),
                inspection.transcriptionConfigFingerprint(),
                "configFingerprint"
        );

        AnimeDubTranscriptSnapshot transcript = transcriptPersistenceService
                .findCovering(
                        sourceContentId,
                        inspection.sourceFingerprint(),
                        inspection.transcriptionConfigFingerprint(),
                        0.0,
                        inspection.durationSeconds()
                )
                .orElseThrow(() -> new IllegalStateException(
                        "Full-episode WhisperX transcript is not ready for sourceContentId="
                                + sourceContentId
                ));

        List<AnimeDubTranscriptCorrectionSubmission.Correction> corrections =
                submission.corrections() == null
                        ? List.of()
                        : submission.corrections();

        Set<Integer> submittedWordIndexes = new HashSet<>();
        String model = correctionModel();

        for (AnimeDubTranscriptCorrectionSubmission.Correction correction : corrections) {
            validateCorrection(correction, transcript.words(), submittedWordIndexes);

            SourceDialogueWord sourceWord = findWordByIndex(
                    transcript.words(),
                    correction.wordIndex()
            );

            AnimeDubTranscriptWordCorrection entity = correctionRepository
                    .findBySourceContentIdAndSourceFingerprintAndConfigFingerprintAndStartTimeSecondsAndEndTimeSeconds(
                            sourceContentId,
                            inspection.sourceFingerprint(),
                            inspection.transcriptionConfigFingerprint(),
                            sourceWord.startTimeSeconds(),
                            sourceWord.endTimeSeconds()
                    )
                    .orElseGet(AnimeDubTranscriptWordCorrection::new);

            entity.setSourceContentId(sourceContentId);
            entity.setSourceFingerprint(inspection.sourceFingerprint());
            entity.setConfigFingerprint(
                    inspection.transcriptionConfigFingerprint()
            );
            entity.setStartTimeSeconds(sourceWord.startTimeSeconds());
            entity.setEndTimeSeconds(sourceWord.endTimeSeconds());
            entity.setOriginalText(sourceWord.text());
            entity.setCorrectedText(correction.correctedText().trim());
            entity.setCorrectionConfidence(correction.confidence());
            entity.setReason(trimToNull(correction.reason()));
            entity.setModel(model);

            correctionRepository.save(entity);
        }

        log.info(
                "[ANIME-TRANSCRIPT-CORRECTION] Applied external lexical corrections. sourceContentId={}, corrections={}, model={}",
                sourceContentId,
                corrections.size(),
                model
        );

        return new AnimeDubTranscriptCorrectionResponse(
                sourceContentId,
                inspection.sourceFingerprint(),
                inspection.transcriptionConfigFingerprint(),
                model,
                corrections.size()
        );
    }

    @Transactional(readOnly = true)
    public List<AnimeDubTranscriptWordCorrection> findAll(
            Long sourceContentId,
            String sourceFingerprint,
            String configFingerprint
    ) {
        return correctionRepository
                .findBySourceContentIdAndSourceFingerprintAndConfigFingerprintOrderByStartTimeSecondsAsc(
                        sourceContentId,
                        sourceFingerprint,
                        configFingerprint
                );
    }

    private void validateCorrection(
            AnimeDubTranscriptCorrectionSubmission.Correction correction,
            List<SourceDialogueWord> words,
            Set<Integer> submittedWordIndexes
    ) {
        if (correction == null) {
            throw new IllegalArgumentException(
                    "Transcript correction entry cannot be null"
            );
        }
        if (correction.wordIndex() == null || correction.wordIndex() < 0) {
            throw new IllegalArgumentException(
                    "Transcript correction wordIndex is invalid: "
                            + correction.wordIndex()
            );
        }
        if (!submittedWordIndexes.add(correction.wordIndex())) {
            throw new IllegalArgumentException(
                    "Duplicate transcript correction wordIndex in submission: "
                            + correction.wordIndex()
            );
        }

        SourceDialogueWord sourceWord = findWordByIndex(
                words,
                correction.wordIndex()
        );

        if (!Objects.equals(sourceWord.text(), correction.originalText())) {
            throw new IllegalArgumentException(
                    "Transcript correction originalText does not match WhisperX word at index "
                            + correction.wordIndex()
                            + ". expected='" + sourceWord.text()
                            + "', submitted='" + correction.originalText() + "'"
            );
        }

        String correctedText = trimToNull(correction.correctedText());
        if (correctedText == null) {
            throw new IllegalArgumentException(
                    "Transcript correction correctedText is required at wordIndex="
                            + correction.wordIndex()
            );
        }
        if (correctedText.length() > MAX_CORRECTED_TEXT_LENGTH) {
            throw new IllegalArgumentException(
                    "Transcript correction correctedText exceeds "
                            + MAX_CORRECTED_TEXT_LENGTH
                            + " characters at wordIndex="
                            + correction.wordIndex()
            );
        }
        if (Objects.equals(sourceWord.text(), correctedText)) {
            throw new IllegalArgumentException(
                    "Transcript correction must change the WhisperX word at wordIndex="
                            + correction.wordIndex()
            );
        }
        if (correction.confidence() != null
                && (!Double.isFinite(correction.confidence())
                || correction.confidence() < 0.0
                || correction.confidence() > 1.0)) {
            throw new IllegalArgumentException(
                    "Transcript correction confidence must be between 0.0 and 1.0 at wordIndex="
                            + correction.wordIndex()
            );
        }
    }


    private SourceDialogueWord findWordByIndex(
            List<SourceDialogueWord> words,
            int wordIndex
    ) {
        return words.stream()
                .filter(word -> word.wordIndex() == wordIndex)
                .findFirst()
                .orElseThrow(() -> new IllegalArgumentException(
                        "Transcript correction wordIndex is outside the current full-episode transcript: "
                                + wordIndex
                ));
    }

    private String correctionModel() {
        String model = trimToNull(intelligenceProperties.externalModel());
        return model == null ? "external-editorial" : model;
    }

    private void validateLocalSource(SourceContent sourceContent) {
        if (sourceContent.getId() == null
                || sourceContent.getUrl() == null
                || !sourceContent.getUrl().startsWith(LOCAL_MEDIA_PREFIX)) {
            throw new IllegalArgumentException(
                    "Transcript correction requires persisted local-media source content"
            );
        }
    }

    private String relativePath(String sourceUrl) {
        return URLDecoder.decode(
                sourceUrl.substring(LOCAL_MEDIA_PREFIX.length()),
                StandardCharsets.UTF_8
        ).replace('\\', '/');
    }

    private void requireExact(
            String submitted,
            String authoritative,
            String fieldName
    ) {
        if (submitted == null || submitted.isBlank()) {
            throw new IllegalArgumentException(
                    fieldName + " is required"
            );
        }
        if (!submitted.equals(authoritative)) {
            throw new IllegalArgumentException(
                    fieldName + " does not match the currently preprocessed episode"
            );
        }
    }

    private String trimToNull(String value) {
        if (value == null) {
            return null;
        }
        String trimmed = value.trim();
        return trimmed.isEmpty() ? null : trimmed;
    }
}
