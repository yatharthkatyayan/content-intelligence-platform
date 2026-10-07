package com.yatharth.contentplatform.content.anime.moment.editorial;

import com.yatharth.contentplatform.content.moment.render.SourceDialogueWord;
import com.yatharth.contentplatform.source.anime.editorial.AnimeEpisodeEditorialContextResponse;
import com.yatharth.contentplatform.source.anime.editorial.AnimeEpisodeEditorialContextService;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptSegmentMaterializer;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

import java.util.List;

/**
 * Ensures external anime editorial planning uses dialogue-rich SourceSegments
 * derived from the READY verified transcript rather than stale sparse subtitle
 * or title-card rows left by older ingest flows.
 */
@Service
@RequiredArgsConstructor
@Slf4j
public class AnimeMomentHookEditorialSegmentService {

    private final AnimeEpisodeEditorialContextService editorialContextService;
    private final AnimeDubTranscriptSegmentMaterializer transcriptSegmentMaterializer;

    public List<SourceSegment> ensureVerifiedDialogueSegments(
            SourceContent sourceContent
    ) {
        if (sourceContent == null || sourceContent.getId() == null) {
            throw new IllegalArgumentException(
                    "Persisted source content is required for external editorial segments"
            );
        }

        AnimeEpisodeEditorialContextResponse context =
                editorialContextService.get(sourceContent.getId());

        if (context.transcript() == null
                || context.transcript().words() == null
                || context.transcript().words().isEmpty()) {
            throw new IllegalStateException(
                    "READY editorial context does not contain aligned transcript words"
            );
        }

        List<SourceDialogueWord> verifiedWords =
                context.transcript().words().stream()
                        .filter(word -> word != null)
                        .filter(word -> word.effectiveText() != null)
                        .filter(word -> !word.effectiveText().isBlank())
                        .filter(word -> Double.isFinite(word.startTimeSeconds()))
                        .filter(word -> Double.isFinite(word.endTimeSeconds()))
                        .filter(word -> word.endTimeSeconds() > word.startTimeSeconds())
                        .map(word -> new SourceDialogueWord(
                                word.wordIndex(),
                                word.effectiveText(),
                                word.startTimeSeconds(),
                                word.endTimeSeconds(),
                                word.whisperConfidence(),
                                true
                        ))
                        .toList();

        if (verifiedWords.isEmpty()) {
            throw new IllegalStateException(
                    "READY editorial context contains no usable verified dialogue words"
            );
        }

        List<SourceSegment> segments =
                transcriptSegmentMaterializer.ensureSegments(
                        sourceContent,
                        verifiedWords
                );

        if (segments.isEmpty()) {
            throw new IllegalStateException(
                    "Verified transcript materialized no source segments"
            );
        }

        log.info(
                "[ANIME-EDITORIAL-SEGMENTS] Verified dialogue segments ready. sourceContentId={}, words={}, segments={}",
                sourceContent.getId(),
                verifiedWords.size(),
                segments.size()
        );

        return List.copyOf(segments);
    }
}
