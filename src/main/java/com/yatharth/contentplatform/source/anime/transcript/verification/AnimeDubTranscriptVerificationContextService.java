package com.yatharth.contentplatform.source.anime.transcript.verification;

import com.yatharth.contentplatform.content.moment.render.SourceDialogueWord;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.anime.workflow.AnimeEpisodeWorkflow;
import com.yatharth.contentplatform.source.anime.workflow.AnimeEpisodeWorkflowRepository;
import com.yatharth.contentplatform.source.anime.transcript.correction.AnimeDubTranscriptCorrectionService;
import com.yatharth.contentplatform.source.anime.transcript.correction.AnimeDubTranscriptWordCorrection;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptPersistenceService;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptSnapshot;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HashMap;
import java.util.HexFormat;
import java.util.List;
import java.util.Map;

@Service
@RequiredArgsConstructor
public class AnimeDubTranscriptVerificationContextService {

    public static final String VERIFICATION_CONTEXT_VERSION =
            "anime-dub-transcript-verification-context-v2";

    private static final String RAW_FINGERPRINT_VERSION =
            "anime-dub-transcript-raw-v1";
    private static final String EFFECTIVE_FINGERPRINT_VERSION =
            "anime-dub-transcript-effective-v1";
    private static final String LOCAL_MEDIA_PREFIX = "local-media:///";
    private static final String TIMING_AUTHORITATIVE_ENGINE = "WHISPER_X";

    private final SourceContentRepository sourceContentRepository;
    private final AnimeEpisodeWorkflowRepository workflowRepository;
    private final AnimeDubTranscriptPersistenceService transcriptPersistenceService;
    private final AnimeDubTranscriptCorrectionService correctionService;

    @Transactional(readOnly = true)
    public AnimeDubTranscriptVerificationContext get(Long sourceContentId) {
        SourceContent sourceContent = sourceContentRepository
                .findById(sourceContentId)
                .orElseThrow(() -> new ResourceNotFoundException(
                        "Source content not found with id: " + sourceContentId
                ));

        validateLocalSource(sourceContent);

        AnimeEpisodeWorkflow workflow = workflowRepository
                .findBySourceContentId(sourceContentId)
                .orElseThrow(() -> new IllegalStateException(
                        "Episode workflow is not available for sourceContentId="
                                + sourceContentId
                ));

        if (workflow.getAnalysisProxyCompletedAt() == null
                || workflow.getAnalysisProxySourceFingerprint() == null
                || workflow.getAnalysisProxySourceFingerprint().isBlank()
                || workflow.getAnalysisProxyConfigFingerprint() == null
                || workflow.getAnalysisProxyConfigFingerprint().isBlank()
                || workflow.getAnalysisProxyFileName() == null
                || workflow.getAnalysisProxyFileName().isBlank()
                || workflow.getAnalysisProxyDurationSeconds() == null
                || workflow.getAnalysisProxyDurationSeconds() <= 0.0) {
            throw new IllegalStateException(
                    "Analysis proxy is not ready for caption validation. sourceContentId="
                            + sourceContentId
            );
        }

        if (workflow.getAudioCompletedAt() == null) {
            throw new IllegalStateException(
                    "Audio preprocessing is not complete for caption validation. sourceContentId="
                            + sourceContentId
            );
        }

        if (workflow.getVideoCompletedAt() == null) {
            throw new IllegalStateException(
                    "Video preprocessing is not complete for caption validation. sourceContentId="
                            + sourceContentId
            );
        }

        AnimeDubTranscriptSnapshot transcript = transcriptPersistenceService
                .findBestFullCoverageForEngine(
                        sourceContentId,
                        workflow.getAnalysisProxySourceFingerprint(),
                        workflow.getAnalysisProxyDurationSeconds(),
                        TIMING_AUTHORITATIVE_ENGINE
                )
                .orElseThrow(() -> new IllegalStateException(
                        "Timing-authoritative full-episode transcript is not ready for sourceContentId="
                                + sourceContentId
                                + "; requiredEngine="
                                + TIMING_AUTHORITATIVE_ENGINE
                ));

        List<AnimeDubTranscriptWordCorrection> corrections = correctionService.findAll(
                sourceContentId,
                transcript.sourceFingerprint(),
                transcript.configFingerprint()
        );

        Map<WordTimingKey, AnimeDubTranscriptWordCorrection> correctionsByTiming =
                new HashMap<>();
        for (AnimeDubTranscriptWordCorrection correction : corrections) {
            correctionsByTiming.put(
                    WordTimingKey.of(
                            correction.getStartTimeSeconds(),
                            correction.getEndTimeSeconds()
                    ),
                    correction
            );
        }

        List<AnimeDubTranscriptVerificationContext.Word> words = transcript.words()
                .stream()
                .map(word -> toVerificationWord(word, correctionsByTiming))
                .toList();

        long validCorrectionCount = words.stream()
                .filter(AnimeDubTranscriptVerificationContext.Word::existingCorrection)
                .count();

        String rawText = transcript.words().stream()
                .map(SourceDialogueWord::text)
                .reduce((left, right) -> left + " " + right)
                .orElse("");

        String currentEffectiveText = words.stream()
                .map(AnimeDubTranscriptVerificationContext.Word::currentEffectiveText)
                .reduce((left, right) -> left + " " + right)
                .orElse("");

        String rawFingerprint = buildFingerprint(
                sourceContentId,
                transcript.sourceFingerprint(),
                transcript.configFingerprint(),
                workflow.getAnalysisProxyDurationSeconds(),
                transcript,
                words,
                false
        );

        String effectiveFingerprint = buildFingerprint(
                sourceContentId,
                transcript.sourceFingerprint(),
                transcript.configFingerprint(),
                workflow.getAnalysisProxyDurationSeconds(),
                transcript,
                words,
                true
        );

        return new AnimeDubTranscriptVerificationContext(
                VERIFICATION_CONTEXT_VERSION,
                rawFingerprint,
                effectiveFingerprint,
                sourceContentId,
                sourceContent.getTitle(),
                transcript.sourceFingerprint(),
                transcript.configFingerprint(),
                workflow.getAnalysisProxyFileName(),
                workflow.getAnalysisProxyConfigFingerprint(),
                workflow.getAnalysisProxyDurationSeconds(),
                workflow.getAnalysisProxyDurationSeconds(),
                transcript.windowStartTimeSeconds(),
                transcript.windowEndTimeSeconds(),
                transcript.audioStreamIndex(),
                transcript.language(),
                transcript.engine(),
                transcript.modelName(),
                words.size(),
                Math.toIntExact(validCorrectionCount),
                rawText,
                currentEffectiveText,
                words
        );
    }

    private AnimeDubTranscriptVerificationContext.Word toVerificationWord(
            SourceDialogueWord word,
            Map<WordTimingKey, AnimeDubTranscriptWordCorrection> correctionsByTiming
    ) {
        AnimeDubTranscriptWordCorrection correction = correctionsByTiming.get(
                WordTimingKey.of(
                        word.startTimeSeconds(),
                        word.endTimeSeconds()
                )
        );

        boolean validCorrection = correction != null
                && correction.getOriginalText().equals(word.text());

        return new AnimeDubTranscriptVerificationContext.Word(
                word.wordIndex(),
                word.text(),
                validCorrection ? correction.getCorrectedText() : word.text(),
                word.startTimeSeconds(),
                word.endTimeSeconds(),
                word.confidence(),
                validCorrection,
                validCorrection ? correction.getCorrectionConfidence() : null,
                validCorrection ? correction.getReason() : null,
                validCorrection ? correction.getModel() : null
        );
    }

    private String buildFingerprint(
            Long sourceContentId,
            String sourceFingerprint,
            String configFingerprint,
            double episodeDurationSeconds,
            AnimeDubTranscriptSnapshot transcript,
            List<AnimeDubTranscriptVerificationContext.Word> words,
            boolean effective
    ) {
        try {
            MessageDigest digest = MessageDigest.getInstance("SHA-256");

            updateDigest(
                    digest,
                    effective ? EFFECTIVE_FINGERPRINT_VERSION : RAW_FINGERPRINT_VERSION
            );
            updateDigest(digest, sourceContentId);
            updateDigest(digest, sourceFingerprint);
            updateDigest(digest, configFingerprint);
            updateDigest(digest, Double.toHexString(episodeDurationSeconds));
            updateDigest(digest, transcript.windowStartTimeSeconds());
            updateDigest(digest, transcript.windowEndTimeSeconds());
            updateDigest(digest, transcript.audioStreamIndex());
            updateDigest(digest, transcript.language());
            updateDigest(digest, transcript.engine());
            updateDigest(digest, transcript.modelName());

            for (AnimeDubTranscriptVerificationContext.Word word : words) {
                updateDigest(digest, word.wordIndex());
                updateDigest(
                        digest,
                        effective ? word.currentEffectiveText() : word.originalText()
                );
                updateDigest(digest, Double.toHexString(word.startTimeSeconds()));
                updateDigest(digest, Double.toHexString(word.endTimeSeconds()));
                updateDigest(
                        digest,
                        word.whisperConfidence() == null
                                ? null
                                : Double.toHexString(word.whisperConfidence())
                );
                if (effective) {
                    updateDigest(digest, word.existingCorrection());
                    updateDigest(digest, word.existingCorrectionModel());
                }
            }

            return HexFormat.of().formatHex(digest.digest());
        } catch (NoSuchAlgorithmException exception) {
            throw new IllegalStateException(
                    "SHA-256 is unavailable for transcript verification fingerprinting",
                    exception
            );
        }
    }

    private void updateDigest(MessageDigest digest, Object value) {
        String text = value == null ? "<null>" : String.valueOf(value);
        digest.update(text.getBytes(StandardCharsets.UTF_8));
        digest.update((byte) 0);
    }

    private void validateLocalSource(SourceContent sourceContent) {
        if (sourceContent.getId() == null
                || sourceContent.getUrl() == null
                || !sourceContent.getUrl().startsWith(LOCAL_MEDIA_PREFIX)) {
            throw new IllegalArgumentException(
                    "Transcript verification context requires persisted local-media source content"
            );
        }
    }

    private record WordTimingKey(long startBits, long endBits) {
        private static WordTimingKey of(double start, double end) {
            return new WordTimingKey(
                    Double.doubleToLongBits(start),
                    Double.doubleToLongBits(end)
            );
        }
    }
}
