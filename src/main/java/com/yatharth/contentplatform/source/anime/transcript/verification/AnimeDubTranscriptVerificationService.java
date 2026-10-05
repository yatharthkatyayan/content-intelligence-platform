package com.yatharth.contentplatform.source.anime.transcript.verification;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.anime.intelligence.AnimeEpisodeIntelligenceProperties;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HexFormat;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Optional;
import java.util.Set;

@Service
@RequiredArgsConstructor
@Slf4j
public class AnimeDubTranscriptVerificationService {

    public static final String VERIFICATION_VERSION =
            "anime-dub-transcript-verification-v2";

    private static final double MIN_VERIFIED_CONFIDENCE = 0.90;
    private static final int MAX_VERIFIED_WORD_LENGTH = 500;
    private static final int MAX_REASON_LENGTH = 4000;

    private final AnimeDubTranscriptVerificationArtifactRepository repository;
    private final AnimeDubTranscriptVerificationContextService contextService;
    private final AnimeEpisodeIntelligenceProperties intelligenceProperties;
    private final ObjectMapper objectMapper;

    @Transactional
    public AnimeDubTranscriptVerificationResponse submit(
            Long sourceContentId,
            AnimeDubTranscriptVerificationSubmission submission
    ) {
        if (submission == null) {
            throw new IllegalArgumentException(
                    "Transcript verification submission is required"
            );
        }

        AnimeDubTranscriptVerificationContext context = contextService.get(sourceContentId);

        requireExact(
                submission.sourceFingerprint(),
                context.sourceFingerprint(),
                "sourceFingerprint"
        );
        requireExact(
                submission.configFingerprint(),
                context.configFingerprint(),
                "configFingerprint"
        );
        requireExact(
                submission.rawTranscriptFingerprint(),
                context.rawTranscriptFingerprint(),
                "rawTranscriptFingerprint"
        );

        ValidationResult validation = validateAndNormalize(context, submission);
        String model = verificationModel();

        AnimeDubTranscriptVerificationArtifact entity = repository
                .findBySourceContentIdAndSourceFingerprintAndConfigFingerprintAndRawTranscriptFingerprintAndVerificationVersionAndModel(
                        sourceContentId,
                        context.sourceFingerprint(),
                        context.configFingerprint(),
                        context.rawTranscriptFingerprint(),
                        VERIFICATION_VERSION,
                        model
                )
                .orElseGet(AnimeDubTranscriptVerificationArtifact::new);

        entity.setSourceContentId(sourceContentId);
        entity.setSourceFingerprint(context.sourceFingerprint());
        entity.setConfigFingerprint(context.configFingerprint());
        entity.setRawTranscriptFingerprint(context.rawTranscriptFingerprint());
        entity.setVerificationVersion(VERIFICATION_VERSION);
        entity.setModel(model);
        entity.setStatus(validation.status().name());
        entity.setWordCount(context.wordCount());
        entity.setSpanCount(validation.spans().size());
        entity.setCorrectedSpanCount(validation.correctedSpanCount());
        entity.setSuppressedSpanCount(validation.suppressedSpanCount());
        entity.setAmbiguousSpanCount(validation.ambiguousSpanCount());
        entity.setVerifiedTranscriptFingerprint(
                validation.verifiedTranscriptFingerprint()
        );
        entity.setVerificationJson(serialize(new PersistedPayload(
                submission.audioReviewArtifactId(),
                submission.audioReviewModel(),
                submission.reviewPassCount(),
                submission.reviewedWordIndexes(),
                validation.verifiedText(),
                validation.spans()
        )));

        AnimeDubTranscriptVerificationArtifact saved = repository.saveAndFlush(entity);

        log.info(
                "[ANIME-TRANSCRIPT-VERIFICATION] Persisted full transcript verification. sourceContentId={}, status={}, words={}, spans={}, correctedSpans={}, suppressedSpans={}, ambiguousSpans={}, model={}",
                sourceContentId,
                validation.status(),
                context.wordCount(),
                validation.spans().size(),
                validation.correctedSpanCount(),
                validation.suppressedSpanCount(),
                validation.ambiguousSpanCount(),
                model
        );

        return toResponse(saved, validation.verifiedText(), validation.spans());
    }

    @Transactional(readOnly = true)
    public AnimeDubTranscriptVerificationResponse getCurrent(Long sourceContentId) {
        AnimeDubTranscriptVerificationContext context = contextService.get(sourceContentId);
        String model = verificationModel();

        AnimeDubTranscriptVerificationArtifact entity = repository
                .findBySourceContentIdAndSourceFingerprintAndConfigFingerprintAndRawTranscriptFingerprintAndVerificationVersionAndModel(
                        sourceContentId,
                        context.sourceFingerprint(),
                        context.configFingerprint(),
                        context.rawTranscriptFingerprint(),
                        VERIFICATION_VERSION,
                        model
                )
                .orElseThrow(() -> new ResourceNotFoundException(
                        "No current full-episode transcript verification exists for sourceContentId="
                                + sourceContentId
                ));

        validateFreshness(entity, context);
        PersistedPayload payload = deserialize(entity.getVerificationJson());
        return toResponse(entity, payload.verifiedText(), payload.spans());
    }

    @Transactional(readOnly = true)
    public AnimeDubTranscriptVerificationResponse getReady(Long sourceContentId) {
        AnimeDubTranscriptVerificationResponse response = getCurrent(sourceContentId);
        if (!response.readyForProduction()) {
            throw new IllegalStateException(
                    "Full-episode transcript verification still needs review for sourceContentId="
                            + sourceContentId
                            + ". ambiguousSpans="
                            + response.ambiguousSpanCount()
            );
        }
        return response;
    }

    /**
     * Returns the current READY full-episode verification when one exists for the
     * immutable WhisperX transcript. Production/editorial paths must call getReady
     * and fail closed when verification is missing or still NEEDS_REVIEW.
     */
    @Transactional(readOnly = true)
    public Optional<AnimeDubTranscriptVerificationResponse> findReady(
            Long sourceContentId
    ) {
        AnimeDubTranscriptVerificationContext context = contextService.get(sourceContentId);
        String model = verificationModel();

        return repository
                .findBySourceContentIdAndSourceFingerprintAndConfigFingerprintAndRawTranscriptFingerprintAndVerificationVersionAndModel(
                        sourceContentId,
                        context.sourceFingerprint(),
                        context.configFingerprint(),
                        context.rawTranscriptFingerprint(),
                        VERIFICATION_VERSION,
                        model
                )
                .flatMap(entity -> {
                    validateFreshness(entity, context);
                    AnimeDubTranscriptVerificationStatus status =
                            AnimeDubTranscriptVerificationStatus.valueOf(entity.getStatus());
                    if (status != AnimeDubTranscriptVerificationStatus.READY) {
                        return Optional.empty();
                    }
                    PersistedPayload payload = deserialize(entity.getVerificationJson());
                    return Optional.of(toResponse(
                            entity,
                            payload.verifiedText(),
                            payload.spans()
                    ));
                });
    }

    private ValidationResult validateAndNormalize(
            AnimeDubTranscriptVerificationContext context,
            AnimeDubTranscriptVerificationSubmission submission
    ) {
        List<AnimeDubTranscriptVerificationContext.Word> transcriptWords =
                context.words() == null ? List.of() : context.words();
        List<AnimeDubTranscriptVerificationSubmission.Span> submittedSpans =
                submission.spans() == null ? List.of() : submission.spans();

        validateTranscriptWordIdentity(transcriptWords);
        validateAudioReviewAttestation(
                context,
                submission,
                transcriptWords
        );

        if (transcriptWords.isEmpty()) {
            if (!submittedSpans.isEmpty()) {
                throw new IllegalArgumentException(
                        "Transcript verification spans must be empty when WhisperX produced no words"
                );
            }
            String fingerprint = verifiedFingerprint(
                    context.rawTranscriptFingerprint(),
                    List.of()
            );
            return new ValidationResult(
                    AnimeDubTranscriptVerificationStatus.READY,
                    "",
                    fingerprint,
                    List.of(),
                    0,
                    0,
                    0
            );
        }

        if (submittedSpans.isEmpty()) {
            throw new IllegalArgumentException(
                    "Transcript verification must cover every WhisperX word; spans are empty"
            );
        }

        Map<Integer, Integer> positionByWordIndex = new HashMap<>();
        for (int position = 0; position < transcriptWords.size(); position++) {
            positionByWordIndex.put(
                    transcriptWords.get(position).wordIndex(),
                    position
            );
        }

        List<AnimeDubTranscriptVerificationResponse.VerifiedSpan> normalized =
                new ArrayList<>();
        int expectedStartPosition = 0;
        int correctedSpanCount = 0;
        int suppressedSpanCount = 0;
        int ambiguousSpanCount = 0;

        for (int order = 0; order < submittedSpans.size(); order++) {
            AnimeDubTranscriptVerificationSubmission.Span submitted =
                    submittedSpans.get(order);
            if (submitted == null) {
                throw new IllegalArgumentException(
                        "Transcript verification span cannot be null at order=" + order
                );
            }

            int startPosition = requireWordPosition(
                    submitted.startWordIndex(),
                    positionByWordIndex,
                    "startWordIndex",
                    order
            );
            int endPosition = requireWordPosition(
                    submitted.endWordIndex(),
                    positionByWordIndex,
                    "endWordIndex",
                    order
            );

            if (endPosition < startPosition) {
                throw new IllegalArgumentException(
                        "Transcript verification span endWordIndex precedes startWordIndex at order="
                                + order
                );
            }
            if (startPosition != expectedStartPosition) {
                int expectedWordIndex = transcriptWords
                        .get(expectedStartPosition)
                        .wordIndex();
                throw new IllegalArgumentException(
                        "Transcript verification must be contiguous with no gaps or overlaps. order="
                                + order
                                + ", expectedStartWordIndex="
                                + expectedWordIndex
                                + ", submittedStartWordIndex="
                                + submitted.startWordIndex()
                );
            }

            List<AnimeDubTranscriptVerificationContext.Word> coveredWords =
                    List.copyOf(transcriptWords.subList(startPosition, endPosition + 1));
            List<String> authoritativeOriginalWords = coveredWords.stream()
                    .map(AnimeDubTranscriptVerificationContext.Word::originalText)
                    .toList();

            if (!Objects.equals(
                    authoritativeOriginalWords,
                    submitted.originalWords()
            )) {
                throw new IllegalArgumentException(
                        "Transcript verification originalWords do not exactly match WhisperX for span order="
                                + order
                                + ". expected="
                                + authoritativeOriginalWords
                                + ", submitted="
                                + submitted.originalWords()
                );
            }

            AnimeDubTranscriptVerificationSpanStatus status = submitted.status();
            if (status == null) {
                throw new IllegalArgumentException(
                        "Transcript verification status is required at span order=" + order
                );
            }

            Double confidence = validateConfidence(
                    submitted.confidence(),
                    status,
                    order
            );
            String reason = validateReason(submitted.reason(), status, order);
            List<String> verifiedWords = normalizeVerifiedWords(
                    submitted.verifiedWords(),
                    status,
                    authoritativeOriginalWords,
                    order
            );

            if (status == AnimeDubTranscriptVerificationSpanStatus.VERIFIED_CORRECTED) {
                correctedSpanCount++;
            } else if (status == AnimeDubTranscriptVerificationSpanStatus.SUPPRESSED_NON_SPEECH) {
                suppressedSpanCount++;
            } else if (status == AnimeDubTranscriptVerificationSpanStatus.AMBIGUOUS) {
                ambiguousSpanCount++;
            }

            List<AnimeDubTranscriptVerificationResponse.WhisperWord> whisperWords =
                    coveredWords.stream()
                            .map(word -> new AnimeDubTranscriptVerificationResponse.WhisperWord(
                                    word.wordIndex(),
                                    word.originalText(),
                                    word.startTimeSeconds(),
                                    word.endTimeSeconds(),
                                    word.whisperConfidence()
                            ))
                            .toList();

            AnimeDubTranscriptVerificationContext.Word first = coveredWords.getFirst();
            AnimeDubTranscriptVerificationContext.Word last = coveredWords.getLast();

            normalized.add(new AnimeDubTranscriptVerificationResponse.VerifiedSpan(
                    order,
                    first.wordIndex(),
                    last.wordIndex(),
                    first.startTimeSeconds(),
                    last.endTimeSeconds(),
                    status,
                    confidence,
                    reason,
                    whisperWords,
                    verifiedWords
            ));

            expectedStartPosition = endPosition + 1;
        }

        if (expectedStartPosition != transcriptWords.size()) {
            int firstMissingWordIndex = transcriptWords
                    .get(expectedStartPosition)
                    .wordIndex();
            throw new IllegalArgumentException(
                    "Transcript verification does not cover the complete WhisperX transcript. firstMissingWordIndex="
                            + firstMissingWordIndex
            );
        }

        AnimeDubTranscriptVerificationStatus artifactStatus =
                ambiguousSpanCount == 0
                        ? AnimeDubTranscriptVerificationStatus.READY
                        : AnimeDubTranscriptVerificationStatus.NEEDS_REVIEW;

        String verifiedText = artifactStatus == AnimeDubTranscriptVerificationStatus.READY
                ? flattenVerifiedText(normalized)
                : null;
        String verifiedFingerprint = artifactStatus == AnimeDubTranscriptVerificationStatus.READY
                ? verifiedFingerprint(context.rawTranscriptFingerprint(), normalized)
                : null;

        return new ValidationResult(
                artifactStatus,
                verifiedText,
                verifiedFingerprint,
                List.copyOf(normalized),
                correctedSpanCount,
                suppressedSpanCount,
                ambiguousSpanCount
        );
    }

    private void validateAudioReviewAttestation(
            AnimeDubTranscriptVerificationContext context,
            AnimeDubTranscriptVerificationSubmission submission,
            List<AnimeDubTranscriptVerificationContext.Word> transcriptWords
    ) {
        requireExact(
                submission.audioReviewArtifactId(),
                context.analysisProxyArtifactId(),
                "audioReviewArtifactId"
        );

        String reviewModel = trimToNull(submission.audioReviewModel());
        if (reviewModel == null) {
            throw new IllegalArgumentException(
                    "audioReviewModel is required"
            );
        }

        Integer passCount = submission.reviewPassCount();
        if (passCount == null || passCount < 2) {
            throw new IllegalArgumentException(
                    "Caption validation requires at least two complete audio review passes"
            );
        }

        List<Integer> reviewed = submission.reviewedWordIndexes() == null
                ? List.of()
                : submission.reviewedWordIndexes();
        List<Integer> expected = transcriptWords.stream()
                .map(AnimeDubTranscriptVerificationContext.Word::wordIndex)
                .toList();

        if (!reviewed.equals(expected)) {
            throw new IllegalArgumentException(
                    "Caption validation must explicitly review every WhisperX word exactly once and in order"
            );
        }
    }

    private void validateTranscriptWordIdentity(
            List<AnimeDubTranscriptVerificationContext.Word> words
    ) {
        Set<Integer> indexes = new HashSet<>();
        int previous = Integer.MIN_VALUE;
        for (AnimeDubTranscriptVerificationContext.Word word : words) {
            if (word == null) {
                throw new IllegalStateException(
                        "Verification context contains a null WhisperX word"
                );
            }
            if (!indexes.add(word.wordIndex())) {
                throw new IllegalStateException(
                        "Verification context contains duplicate WhisperX wordIndex="
                                + word.wordIndex()
                );
            }
            if (previous != Integer.MIN_VALUE && word.wordIndex() <= previous) {
                throw new IllegalStateException(
                        "Verification context WhisperX words are not strictly ordered by wordIndex"
                );
            }
            previous = word.wordIndex();
        }
    }

    private int requireWordPosition(
            Integer wordIndex,
            Map<Integer, Integer> positionByWordIndex,
            String fieldName,
            int order
    ) {
        if (wordIndex == null) {
            throw new IllegalArgumentException(
                    fieldName + " is required at transcript verification span order=" + order
            );
        }
        Integer position = positionByWordIndex.get(wordIndex);
        if (position == null) {
            throw new IllegalArgumentException(
                    fieldName + " is outside the current WhisperX transcript at span order="
                            + order
                            + ": "
                            + wordIndex
            );
        }
        return position;
    }

    private Double validateConfidence(
            Double confidence,
            AnimeDubTranscriptVerificationSpanStatus status,
            int order
    ) {
        if (confidence != null
                && (!Double.isFinite(confidence)
                || confidence < 0.0
                || confidence > 1.0)) {
            throw new IllegalArgumentException(
                    "Transcript verification confidence must be between 0.0 and 1.0 at span order="
                            + order
            );
        }

        if (status != AnimeDubTranscriptVerificationSpanStatus.AMBIGUOUS) {
            if (confidence == null || confidence < MIN_VERIFIED_CONFIDENCE) {
                throw new IllegalArgumentException(
                        "Verified transcript span requires confidence >= "
                                + MIN_VERIFIED_CONFIDENCE
                                + " at order="
                                + order
                                + ". Use AMBIGUOUS when the wording is not sufficiently certain."
                );
            }
        }

        return confidence;
    }

    private String validateReason(
            String reason,
            AnimeDubTranscriptVerificationSpanStatus status,
            int order
    ) {
        String normalized = trimToNull(reason);
        boolean reasonRequired = status == AnimeDubTranscriptVerificationSpanStatus.VERIFIED_CORRECTED
                || status == AnimeDubTranscriptVerificationSpanStatus.SUPPRESSED_NON_SPEECH
                || status == AnimeDubTranscriptVerificationSpanStatus.AMBIGUOUS;

        if (reasonRequired && normalized == null) {
            throw new IllegalArgumentException(
                    "Transcript verification reason is required for status="
                            + status
                            + " at span order="
                            + order
            );
        }
        if (normalized != null && normalized.length() > MAX_REASON_LENGTH) {
            throw new IllegalArgumentException(
                    "Transcript verification reason exceeds "
                            + MAX_REASON_LENGTH
                            + " characters at span order="
                            + order
            );
        }
        return normalized;
    }

    private List<String> normalizeVerifiedWords(
            List<String> submittedVerifiedWords,
            AnimeDubTranscriptVerificationSpanStatus status,
            List<String> originalWords,
            int order
    ) {
        List<String> verifiedWords = submittedVerifiedWords == null
                ? List.of()
                : submittedVerifiedWords.stream()
                        .map(word -> normalizeVerifiedWord(word, order))
                        .toList();

        switch (status) {
            case VERIFIED_UNCHANGED -> {
                if (!verifiedWords.equals(originalWords)) {
                    throw new IllegalArgumentException(
                            "VERIFIED_UNCHANGED span must preserve the exact WhisperX words at order="
                                    + order
                    );
                }
            }
            case VERIFIED_CORRECTED -> {
                if (verifiedWords.isEmpty()) {
                    throw new IllegalArgumentException(
                            "VERIFIED_CORRECTED span requires at least one verified word at order="
                                    + order
                    );
                }
                if (verifiedWords.equals(originalWords)) {
                    throw new IllegalArgumentException(
                            "VERIFIED_CORRECTED span must change the WhisperX lexical content at order="
                                    + order
                    );
                }
            }
            case SUPPRESSED_NON_SPEECH, AMBIGUOUS -> {
                if (!verifiedWords.isEmpty()) {
                    throw new IllegalArgumentException(
                            status
                                    + " span must not provide production verifiedWords at order="
                                    + order
                    );
                }
            }
        }

        return verifiedWords;
    }

    private String normalizeVerifiedWord(String value, int order) {
        String normalized = trimToNull(value);
        if (normalized == null) {
            throw new IllegalArgumentException(
                    "Transcript verification verifiedWords cannot contain blank entries at span order="
                            + order
            );
        }
        if (normalized.length() > MAX_VERIFIED_WORD_LENGTH) {
            throw new IllegalArgumentException(
                    "Transcript verification verified word exceeds "
                            + MAX_VERIFIED_WORD_LENGTH
                            + " characters at span order="
                            + order
            );
        }
        return normalized;
    }

    private String flattenVerifiedText(
            List<AnimeDubTranscriptVerificationResponse.VerifiedSpan> spans
    ) {
        return spans.stream()
                .filter(span -> span.status()
                        != AnimeDubTranscriptVerificationSpanStatus.SUPPRESSED_NON_SPEECH)
                .flatMap(span -> span.verifiedWords().stream())
                .reduce((left, right) -> left + " " + right)
                .orElse("");
    }

    private String verifiedFingerprint(
            String rawTranscriptFingerprint,
            List<AnimeDubTranscriptVerificationResponse.VerifiedSpan> spans
    ) {
        try {
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            updateDigest(digest, VERIFICATION_VERSION);
            updateDigest(digest, rawTranscriptFingerprint);

            for (AnimeDubTranscriptVerificationResponse.VerifiedSpan span : spans) {
                updateDigest(digest, span.order());
                updateDigest(digest, span.startWordIndex());
                updateDigest(digest, span.endWordIndex());
                updateDigest(digest, span.status().name());
                for (String verifiedWord : span.verifiedWords()) {
                    updateDigest(digest, verifiedWord);
                }
            }

            return HexFormat.of().formatHex(digest.digest());
        } catch (NoSuchAlgorithmException exception) {
            throw new IllegalStateException(
                    "SHA-256 is unavailable for verified transcript fingerprinting",
                    exception
            );
        }
    }

    private void validateFreshness(
            AnimeDubTranscriptVerificationArtifact entity,
            AnimeDubTranscriptVerificationContext context
    ) {
        requireExact(entity.getSourceFingerprint(), context.sourceFingerprint(), "sourceFingerprint");
        requireExact(entity.getConfigFingerprint(), context.configFingerprint(), "configFingerprint");
        requireExact(
                entity.getRawTranscriptFingerprint(),
                context.rawTranscriptFingerprint(),
                "rawTranscriptFingerprint"
        );
        if (!Objects.equals(entity.getWordCount(), context.wordCount())) {
            throw new IllegalStateException(
                    "Persisted transcript verification wordCount is stale for sourceContentId="
                            + context.sourceContentId()
            );
        }
    }

    private AnimeDubTranscriptVerificationResponse toResponse(
            AnimeDubTranscriptVerificationArtifact entity,
            String verifiedText,
            List<AnimeDubTranscriptVerificationResponse.VerifiedSpan> spans
    ) {
        AnimeDubTranscriptVerificationStatus status =
                AnimeDubTranscriptVerificationStatus.valueOf(entity.getStatus());
        return new AnimeDubTranscriptVerificationResponse(
                entity.getSourceContentId(),
                entity.getSourceFingerprint(),
                entity.getConfigFingerprint(),
                entity.getRawTranscriptFingerprint(),
                entity.getVerificationVersion(),
                entity.getModel(),
                status,
                status == AnimeDubTranscriptVerificationStatus.READY,
                entity.getWordCount(),
                entity.getSpanCount(),
                entity.getCorrectedSpanCount(),
                entity.getSuppressedSpanCount(),
                entity.getAmbiguousSpanCount(),
                entity.getVerifiedTranscriptFingerprint(),
                verifiedText,
                spans
        );
    }

    private String verificationModel() {
        String configured = trimToNull(intelligenceProperties.externalModel());
        return configured == null ? "external-transcript-verifier" : configured;
    }

    private void requireExact(
            String submitted,
            String authoritative,
            String fieldName
    ) {
        if (submitted == null || submitted.isBlank()) {
            throw new IllegalArgumentException(fieldName + " is required");
        }
        if (!submitted.equals(authoritative)) {
            throw new IllegalArgumentException(
                    fieldName + " does not match the current immutable WhisperX transcript"
            );
        }
    }

    private String serialize(PersistedPayload payload) {
        try {
            return objectMapper.writeValueAsString(payload);
        } catch (JsonProcessingException exception) {
            throw new IllegalStateException(
                    "Failed to serialize full transcript verification artifact",
                    exception
            );
        }
    }

    private PersistedPayload deserialize(String json) {
        try {
            return objectMapper.readValue(json, PersistedPayload.class);
        } catch (JsonProcessingException exception) {
            throw new IllegalStateException(
                    "Failed to deserialize full transcript verification artifact",
                    exception
            );
        }
    }

    private void updateDigest(MessageDigest digest, Object value) {
        String text = value == null ? "<null>" : String.valueOf(value);
        digest.update(text.getBytes(StandardCharsets.UTF_8));
        digest.update((byte) 0);
    }

    private String trimToNull(String value) {
        if (value == null) {
            return null;
        }
        String trimmed = value.trim();
        return trimmed.isEmpty() ? null : trimmed;
    }

    public record PersistedPayload(
            String audioReviewArtifactId,
            String audioReviewModel,
            Integer reviewPassCount,
            List<Integer> reviewedWordIndexes,
            String verifiedText,
            List<AnimeDubTranscriptVerificationResponse.VerifiedSpan> spans
    ) {
    }

    private record ValidationResult(
            AnimeDubTranscriptVerificationStatus status,
            String verifiedText,
            String verifiedTranscriptFingerprint,
            List<AnimeDubTranscriptVerificationResponse.VerifiedSpan> spans,
            int correctedSpanCount,
            int suppressedSpanCount,
            int ambiguousSpanCount
    ) {
    }
}
