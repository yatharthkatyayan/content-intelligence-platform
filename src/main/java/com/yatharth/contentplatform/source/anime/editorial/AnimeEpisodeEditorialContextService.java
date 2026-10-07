package com.yatharth.contentplatform.source.anime.editorial;

import com.yatharth.contentplatform.content.moment.render.SourceDialogueWord;
import com.yatharth.contentplatform.content.moment.render.VideoShotEdit;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.anime.LocalAnimeMediaClient;
import com.yatharth.contentplatform.source.anime.transcript.correction.AnimeDubTranscriptCorrectionService;
import com.yatharth.contentplatform.source.anime.transcript.correction.AnimeDubTranscriptWordCorrection;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptPersistenceService;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptSnapshot;
import com.yatharth.contentplatform.source.anime.transcript.verification.AnimeDubTranscriptVerificationResponse;
import com.yatharth.contentplatform.source.anime.transcript.verification.AnimeDubTranscriptVerificationService;
import com.yatharth.contentplatform.source.anime.video.AnimeEpisodeVideoAnalysisService;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Objects;
import java.util.Optional;

@Service
@RequiredArgsConstructor
public class AnimeEpisodeEditorialContextService {

    public static final String CONTEXT_VERSION = "anime-editorial-context-v1";
    private static final String LOCAL_MEDIA_PREFIX = "local-media:///";

    private final SourceContentRepository sourceContentRepository;
    private final LocalAnimeMediaClient mediaClient;
    private final AnimeDubTranscriptPersistenceService transcriptPersistenceService;
    private final AnimeDubTranscriptCorrectionService correctionService;
    private final AnimeDubTranscriptVerificationService verificationService;
    private final AnimeEpisodeVideoAnalysisService videoAnalysisService;

    @Transactional(readOnly = true)
    public AnimeEpisodeEditorialContextResponse get(Long sourceContentId) {
        SourceContent sourceContent = sourceContentRepository
                .findById(sourceContentId)
                .orElseThrow(() -> new ResourceNotFoundException(
                        "Source content not found with id: " + sourceContentId
                ));

        validateLocalSource(sourceContent);

        LocalAnimeMediaClient.Inspection inspection = mediaClient.inspect(
                relativePath(sourceContent.getUrl())
        );

        // Production/editorial use requires a READY verification for the complete
        // immutable timing-authoritative transcript. The media worker's current
        // transcription provider/config can change after preprocessing (for example
        // WHISPER_X -> GROQ_WHISPER), so editorial lookup must follow the persisted
        // READY verification identity instead of today's media-worker config.
        verificationService.getReady(sourceContentId);
        Optional<AnimeDubTranscriptVerificationResponse> readyVerification =
                verificationService.findReady(sourceContentId);

        String authoritativeTranscriptConfigFingerprint = readyVerification
                .map(AnimeDubTranscriptVerificationResponse::configFingerprint)
                .filter(value -> value != null && !value.isBlank())
                .orElse(inspection.transcriptionConfigFingerprint());

        AnimeDubTranscriptSnapshot transcript = transcriptPersistenceService
                .findCovering(
                        sourceContentId,
                        inspection.sourceFingerprint(),
                        authoritativeTranscriptConfigFingerprint,
                        0.0,
                        inspection.durationSeconds()
                )
                .orElseThrow(() -> new IllegalStateException(
                        "Full-episode verified WhisperX transcript is not ready for sourceContentId="
                                + sourceContentId
                                + ", configFingerprint="
                                + authoritativeTranscriptConfigFingerprint
                ));

        List<AnimeDubTranscriptWordCorrection> corrections = correctionService.findAll(
                sourceContentId,
                inspection.sourceFingerprint(),
                authoritativeTranscriptConfigFingerprint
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

        Map<Integer, VerificationWordOverlay> verificationByWordIndex =
                readyVerification
                        .map(this::materializeVerificationOverlay)
                        .orElseGet(Map::of);

        if (readyVerification.isPresent()
                && verificationByWordIndex.size() != transcript.words().size()) {
            throw new IllegalStateException(
                    "READY transcript verification does not cover every WhisperX word for sourceContentId="
                            + sourceContentId
            );
        }

        List<AnimeEpisodeEditorialContextResponse.Word> words = transcript.words()
                .stream()
                .map(word -> toEditorialWord(
                        word,
                        correctionsByTiming,
                        verificationByWordIndex
                ))
                .toList();

        String effectiveText = words.stream()
                .map(AnimeEpisodeEditorialContextResponse.Word::effectiveText)
                .filter(text -> text != null && !text.isBlank())
                .reduce((left, right) -> left + " " + right)
                .orElse("");

        AnimeEpisodeVideoAnalysisService.EpisodeAnalysisSnapshot video =
                videoAnalysisService.findCachedEpisodeAnalysis(
                        sourceContent,
                        inspection.sourceFingerprint()
                );

        if (video == null) {
            throw new IllegalStateException(
                    "Full-episode video preprocessing is not ready for sourceContentId="
                            + sourceContentId
            );
        }

        String contextFingerprint = buildContextFingerprint(
                sourceContentId,
                inspection.sourceFingerprint(),
                authoritativeTranscriptConfigFingerprint,
                inspection.durationSeconds(),
                readyVerification
                        .map(AnimeDubTranscriptVerificationResponse::verifiedTranscriptFingerprint)
                        .orElse(null),
                words,
                video
        );

        return new AnimeEpisodeEditorialContextResponse(
                CONTEXT_VERSION,
                contextFingerprint,
                sourceContentId,
                sourceContent.getTitle(),
                sourceContent.getDescription(),
                sourceContent.getUrl(),
                inspection.sourceFingerprint(),
                authoritativeTranscriptConfigFingerprint,
                inspection.durationSeconds(),
                new AnimeEpisodeEditorialContextResponse.Transcript(
                        transcript.language(),
                        transcript.engine(),
                        transcript.modelName(),
                        words.size(),
                        effectiveText,
                        words
                ),
                new AnimeEpisodeEditorialContextResponse.VideoAnalysis(
                        video.analysisVersion(),
                        video.chunkSeconds(),
                        video.editCount(),
                        video.edits()
                )
        );
    }

    private AnimeEpisodeEditorialContextResponse.Word toEditorialWord(
            SourceDialogueWord word,
            Map<WordTimingKey, AnimeDubTranscriptWordCorrection> correctionsByTiming,
            Map<Integer, VerificationWordOverlay> verificationByWordIndex
    ) {
        VerificationWordOverlay verification = verificationByWordIndex.get(
                word.wordIndex()
        );

        if (verification != null) {
            if (!Objects.equals(verification.originalText(), word.text())) {
                throw new IllegalStateException(
                        "READY transcript verification no longer matches WhisperX wordIndex="
                                + word.wordIndex()
                );
            }

            boolean corrected = !Objects.equals(
                    word.text(),
                    verification.effectiveText()
            );

            return new AnimeEpisodeEditorialContextResponse.Word(
                    word.wordIndex(),
                    word.text(),
                    verification.effectiveText(),
                    word.startTimeSeconds(),
                    word.endTimeSeconds(),
                    word.confidence(),
                    corrected,
                    corrected ? verification.confidence() : null,
                    corrected ? verification.reason() : null,
                    corrected ? verification.model() : null
            );
        }

        AnimeDubTranscriptWordCorrection correction = correctionsByTiming.get(
                WordTimingKey.of(
                        word.startTimeSeconds(),
                        word.endTimeSeconds()
                )
        );

        boolean validCorrection = correction != null
                && correction.getOriginalText().equals(word.text());

        return new AnimeEpisodeEditorialContextResponse.Word(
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

    private Map<Integer, VerificationWordOverlay> materializeVerificationOverlay(
            AnimeDubTranscriptVerificationResponse verification
    ) {
        if (!verification.readyForProduction()) {
            throw new IllegalArgumentException(
                    "Only READY transcript verification can materialize into editorial context"
            );
        }

        Map<Integer, VerificationWordOverlay> result = new HashMap<>();

        for (AnimeDubTranscriptVerificationResponse.VerifiedSpan span : verification.spans()) {
            List<AnimeDubTranscriptVerificationResponse.WhisperWord> whisperWords =
                    span.whisperWords() == null ? List.of() : span.whisperWords();
            List<String> verifiedWords =
                    span.verifiedWords() == null ? List.of() : span.verifiedWords();

            List<String> effectiveBySourceWord = switch (span.status()) {
                case VERIFIED_UNCHANGED -> {
                    if (whisperWords.size() != verifiedWords.size()) {
                        throw new IllegalStateException(
                                "READY VERIFIED_UNCHANGED span has mismatched word counts. order="
                                        + span.order()
                        );
                    }
                    yield List.copyOf(verifiedWords);
                }
                case VERIFIED_CORRECTED -> alignVerifiedWordsToWhisper(
                        whisperWords,
                        verifiedWords
                );
                case SUPPRESSED_NON_SPEECH -> whisperWords.stream()
                        .map(word -> "")
                        .toList();
                case AMBIGUOUS -> throw new IllegalStateException(
                        "READY transcript verification cannot contain AMBIGUOUS span. order="
                                + span.order()
                );
            };

            for (int index = 0; index < whisperWords.size(); index++) {
                AnimeDubTranscriptVerificationResponse.WhisperWord whisperWord =
                        whisperWords.get(index);
                VerificationWordOverlay previous = result.put(
                        whisperWord.wordIndex(),
                        new VerificationWordOverlay(
                                whisperWord.originalText(),
                                effectiveBySourceWord.get(index),
                                span.confidence(),
                                span.reason(),
                                verification.model()
                        )
                );
                if (previous != null) {
                    throw new IllegalStateException(
                            "READY transcript verification contains duplicate wordIndex="
                                    + whisperWord.wordIndex()
                    );
                }
            }
        }

        return Map.copyOf(result);
    }

    /**
     * Aligns an arbitrary corrected token sequence back onto immutable WhisperX word
     * indexes. Exact lexical matches are used as anchors. Inserted verified tokens
     * attach to the next matching source word (or the previous word at the end);
     * merged/deleted source tokens retain their index with either joined text or an
     * empty effectiveText. This keeps timing/index identity immutable while allowing
     * one-to-many, many-to-one, and suppression semantics.
     */
    private List<String> alignVerifiedWordsToWhisper(
            List<AnimeDubTranscriptVerificationResponse.WhisperWord> whisperWords,
            List<String> verifiedWords
    ) {
        int sourceCount = whisperWords.size();
        int verifiedCount = verifiedWords.size();

        if (sourceCount == 0) {
            if (!verifiedWords.isEmpty()) {
                throw new IllegalStateException(
                        "Verified transcript span has text but no WhisperX words"
                );
            }
            return List.of();
        }

        List<List<String>> buckets = new ArrayList<>(sourceCount);
        for (int index = 0; index < sourceCount; index++) {
            buckets.add(new ArrayList<>());
        }

        int[][] lcs = new int[sourceCount + 1][verifiedCount + 1];
        for (int source = sourceCount - 1; source >= 0; source--) {
            for (int verified = verifiedCount - 1; verified >= 0; verified--) {
                if (sameLexicalToken(
                        whisperWords.get(source).originalText(),
                        verifiedWords.get(verified)
                )) {
                    lcs[source][verified] = 1 + lcs[source + 1][verified + 1];
                } else {
                    lcs[source][verified] = Math.max(
                            lcs[source + 1][verified],
                            lcs[source][verified + 1]
                    );
                }
            }
        }

        List<IndexPair> anchors = new ArrayList<>();
        int source = 0;
        int verified = 0;
        while (source < sourceCount && verified < verifiedCount) {
            if (sameLexicalToken(
                    whisperWords.get(source).originalText(),
                    verifiedWords.get(verified)
            )) {
                anchors.add(new IndexPair(source, verified));
                source++;
                verified++;
            } else if (lcs[source + 1][verified] >= lcs[source][verified + 1]) {
                source++;
            } else {
                verified++;
            }
        }

        int previousSource = -1;
        int previousVerified = -1;
        for (int anchorIndex = 0; anchorIndex <= anchors.size(); anchorIndex++) {
            int nextSource = anchorIndex < anchors.size()
                    ? anchors.get(anchorIndex).sourceIndex()
                    : sourceCount;
            int nextVerified = anchorIndex < anchors.size()
                    ? anchors.get(anchorIndex).verifiedIndex()
                    : verifiedCount;

            distributeUnmatchedRegion(
                    buckets,
                    verifiedWords,
                    previousSource + 1,
                    nextSource,
                    previousVerified + 1,
                    nextVerified,
                    previousSource,
                    nextSource < sourceCount ? nextSource : null
            );

            if (anchorIndex < anchors.size()) {
                buckets.get(nextSource).add(verifiedWords.get(nextVerified));
                previousSource = nextSource;
                previousVerified = nextVerified;
            }
        }

        return buckets.stream()
                .map(tokens -> String.join(" ", tokens))
                .toList();
    }

    private void distributeUnmatchedRegion(
            List<List<String>> buckets,
            List<String> verifiedWords,
            int sourceStartInclusive,
            int sourceEndExclusive,
            int verifiedStartInclusive,
            int verifiedEndExclusive,
            int previousSourceIndex,
            Integer nextSourceIndex
    ) {
        int sourceCount = sourceEndExclusive - sourceStartInclusive;
        int verifiedCount = verifiedEndExclusive - verifiedStartInclusive;

        if (verifiedCount == 0) {
            return;
        }

        List<String> tokens = verifiedWords.subList(
                verifiedStartInclusive,
                verifiedEndExclusive
        );

        if (sourceCount == 0) {
            if (nextSourceIndex != null) {
                buckets.get(nextSourceIndex).addAll(0, tokens);
                return;
            }
            if (previousSourceIndex >= 0) {
                buckets.get(previousSourceIndex).addAll(tokens);
                return;
            }
            throw new IllegalStateException(
                    "Unable to attach verified transcript insertion to WhisperX timing"
            );
        }

        if (sourceCount == 1) {
            buckets.get(sourceStartInclusive).addAll(tokens);
            return;
        }

        if (verifiedCount <= sourceCount) {
            for (int index = 0; index < verifiedCount; index++) {
                buckets.get(sourceStartInclusive + index).add(tokens.get(index));
            }
            return;
        }

        for (int index = 0; index < sourceCount - 1; index++) {
            buckets.get(sourceStartInclusive + index).add(tokens.get(index));
        }
        buckets.get(sourceEndExclusive - 1).addAll(
                tokens.subList(sourceCount - 1, tokens.size())
        );
    }

    private boolean sameLexicalToken(String left, String right) {
        return normalizeLexicalToken(left).equals(normalizeLexicalToken(right));
    }

    private String normalizeLexicalToken(String value) {
        if (value == null) {
            return "";
        }
        return value
                .toLowerCase(Locale.ROOT)
                .replaceAll("[^\\p{L}\\p{N}']+", "");
    }

    private String buildContextFingerprint(
            Long sourceContentId,
            String sourceFingerprint,
            String transcriptionConfigFingerprint,
            double episodeDurationSeconds,
            String verifiedTranscriptFingerprint,
            List<AnimeEpisodeEditorialContextResponse.Word> words,
            AnimeEpisodeVideoAnalysisService.EpisodeAnalysisSnapshot video
    ) {
        try {
            MessageDigest digest = MessageDigest.getInstance("SHA-256");

            updateDigest(digest, CONTEXT_VERSION);
            updateDigest(digest, sourceContentId);
            updateDigest(digest, sourceFingerprint);
            updateDigest(digest, transcriptionConfigFingerprint);
            updateDigest(digest, Double.toHexString(episodeDurationSeconds));
            updateDigest(digest, verifiedTranscriptFingerprint);

            for (AnimeEpisodeEditorialContextResponse.Word word : words) {
                updateDigest(digest, word.wordIndex());
                updateDigest(digest, word.originalText());
                updateDigest(digest, word.effectiveText());
                updateDigest(digest, Double.toHexString(word.startTimeSeconds()));
                updateDigest(digest, Double.toHexString(word.endTimeSeconds()));
                updateDigest(digest, word.corrected());
                updateDigest(digest, word.correctionModel());
            }

            updateDigest(digest, video.analysisVersion());
            updateDigest(digest, video.chunkSeconds());
            updateDigest(digest, video.editCount());

            for (VideoShotEdit edit : video.edits()) {
                updateDigest(digest, edit.sceneOrder());
                updateDigest(digest, edit.startTimeSeconds());
                updateDigest(digest, edit.endTimeSeconds());
                updateDigest(digest, edit.framing());
                updateDigest(digest, edit.motion());
                updateDigest(digest, edit.faceCount());
                updateDigest(digest, edit.focusX());
                updateDigest(digest, edit.confidence());
            }

            return java.util.HexFormat.of().formatHex(digest.digest());
        } catch (NoSuchAlgorithmException exception) {
            throw new IllegalStateException(
                    "SHA-256 is unavailable for editorial context fingerprinting",
                    exception
            );
        }
    }

    private void updateDigest(
            MessageDigest digest,
            Object value
    ) {
        String text = value == null ? "<null>" : String.valueOf(value);
        digest.update(text.getBytes(StandardCharsets.UTF_8));
        digest.update((byte) 0);
    }

    private void validateLocalSource(SourceContent sourceContent) {
        if (sourceContent.getId() == null
                || sourceContent.getUrl() == null
                || !sourceContent.getUrl().startsWith(LOCAL_MEDIA_PREFIX)) {
            throw new IllegalArgumentException(
                    "Editorial context requires persisted local-media source content"
            );
        }
    }

    private String relativePath(String sourceUrl) {
        return URLDecoder.decode(
                sourceUrl.substring(LOCAL_MEDIA_PREFIX.length()),
                StandardCharsets.UTF_8
        ).replace('\\', '/');
    }

    private record VerificationWordOverlay(
            String originalText,
            String effectiveText,
            Double confidence,
            String reason,
            String model
    ) {
    }

    private record IndexPair(int sourceIndex, int verifiedIndex) {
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
