package com.yatharth.contentplatform.content.anime.moment.editorial;

import com.yatharth.contentplatform.content.moment.render.SourceDialogueWord;
import com.yatharth.contentplatform.source.anime.editorial.AnimeEpisodeEditorialContextResponse;
import com.yatharth.contentplatform.source.anime.editorial.AnimeEpisodeEditorialContextService;
import com.yatharth.contentplatform.source.anime.transcript.service.AnimeDubTranscriptSegmentMaterializer;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import org.junit.jupiter.api.Test;

import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

class AnimeMomentHookEditorialSegmentServiceTests {

    @Test
    void repairsPlanningSegmentsFromReadyVerifiedEffectiveTranscriptWords() {
        AnimeEpisodeEditorialContextService contextService =
                mock(AnimeEpisodeEditorialContextService.class);
        AnimeDubTranscriptSegmentMaterializer segmentMaterializer =
                mock(AnimeDubTranscriptSegmentMaterializer.class);

        SourceContent source = new SourceContent();
        source.setId(94L);

        AnimeEpisodeEditorialContextResponse context =
                new AnimeEpisodeEditorialContextResponse(
                        "anime-editorial-context-v1",
                        "context",
                        94L,
                        "episode",
                        "",
                        "local-media:///episode.mkv",
                        "source",
                        "config",
                        100.0,
                        new AnimeEpisodeEditorialContextResponse.Transcript(
                                "en",
                                "WHISPER_X",
                                "distil-large-v3",
                                3,
                                "Satoru Gojo",
                                List.of(
                                        new AnimeEpisodeEditorialContextResponse.Word(
                                                10,
                                                "Saturu",
                                                "Satoru",
                                                1.0,
                                                1.4,
                                                0.86,
                                                true,
                                                0.99,
                                                "verified spelling",
                                                "gpt-5.6-sol"
                                        ),
                                        new AnimeEpisodeEditorialContextResponse.Word(
                                                11,
                                                "duplicate",
                                                "",
                                                1.41,
                                                1.45,
                                                0.20,
                                                true,
                                                0.99,
                                                "suppressed overlap",
                                                "gpt-5.6-sol"
                                        ),
                                        new AnimeEpisodeEditorialContextResponse.Word(
                                                12,
                                                "Gojo",
                                                "Gojo",
                                                1.5,
                                                1.9,
                                                0.95,
                                                false,
                                                null,
                                                null,
                                                null
                                        )
                                )
                        ),
                        new AnimeEpisodeEditorialContextResponse.VideoAnalysis(
                                "anime-shot-v1",
                                60,
                                0,
                                List.of()
                        )
                );

        SourceSegment repaired = new SourceSegment();
        repaired.setId(500L);
        repaired.setSegmentIndex(0);
        repaired.setStartTimeSeconds(1);
        repaired.setEndTimeSeconds(2);
        repaired.setText("Satoru Gojo");

        when(contextService.get(94L)).thenReturn(context);
        when(segmentMaterializer.ensureSegments(
                eq(source),
                org.mockito.ArgumentMatchers.<SourceDialogueWord>anyList()
        )).thenReturn(List.of(repaired));

        AnimeMomentHookEditorialSegmentService service =
                new AnimeMomentHookEditorialSegmentService(
                        contextService,
                        segmentMaterializer
                );

        List<SourceSegment> result =
                service.ensureVerifiedDialogueSegments(source);

        assertThat(result).containsExactly(repaired);

        @SuppressWarnings("unchecked")
        var captor =
                org.mockito.ArgumentCaptor.forClass(
                        (Class<List<SourceDialogueWord>>) (Class<?>) List.class
                );
        verify(segmentMaterializer).ensureSegments(eq(source), captor.capture());

        assertThat(captor.getValue())
                .extracting(SourceDialogueWord::wordIndex)
                .containsExactly(10, 12);
        assertThat(captor.getValue())
                .extracting(SourceDialogueWord::text)
                .containsExactly("Satoru", "Gojo");
        assertThat(captor.getValue())
                .allMatch(word -> Boolean.TRUE.equals(word.verified()));
    }
}
