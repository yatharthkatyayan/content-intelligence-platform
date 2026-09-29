package com.yatharth.contentplatform.source.anime.editorial;

import com.yatharth.contentplatform.content.moment.render.SourceDialogueWord;
import com.yatharth.contentplatform.content.moment.render.VideoShotEdit;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.anime.LocalAnimeMediaClient;
import com.yatharth.contentplatform.source.anime.transcript.correction.AnimeDubTranscriptCorrectionService;
import com.yatharth.contentplatform.source.anime.transcript.correction.AnimeDubTranscriptWordCorrection;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptPersistenceService;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptSnapshot;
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
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Service
@RequiredArgsConstructor
public class AnimeEpisodeEditorialContextService {

    public static final String CONTEXT_VERSION = "anime-editorial-context-v1";
    private static final String LOCAL_MEDIA_PREFIX = "local-media:///";

    private final SourceContentRepository sourceContentRepository;
    private final LocalAnimeMediaClient mediaClient;
    private final AnimeDubTranscriptPersistenceService transcriptPersistenceService;
    private final AnimeDubTranscriptCorrectionService correctionService;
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

        List<AnimeDubTranscriptWordCorrection> corrections = correctionService.findAll(
                sourceContentId,
                inspection.sourceFingerprint(),
                inspection.transcriptionConfigFingerprint()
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

        List<AnimeEpisodeEditorialContextResponse.Word> words = transcript.words()
                .stream()
                .map(word -> toEditorialWord(word, correctionsByTiming))
                .toList();

        String effectiveText = words.stream()
                .map(AnimeEpisodeEditorialContextResponse.Word::effectiveText)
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
                inspection.transcriptionConfigFingerprint(),
                inspection.durationSeconds(),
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
                inspection.transcriptionConfigFingerprint(),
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

    private String buildContextFingerprint(
            Long sourceContentId,
            String sourceFingerprint,
            String transcriptionConfigFingerprint,
            double episodeDurationSeconds,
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

    private record WordTimingKey(long startBits, long endBits) {
        private static WordTimingKey of(double start, double end) {
            return new WordTimingKey(
                    Double.doubleToLongBits(start),
                    Double.doubleToLongBits(end)
            );
        }
    }
}
