package com.yatharth.contentplatform.source.anime.transcript.service;

import com.yatharth.contentplatform.content.moment.render.SourceDialogueWord;
import com.yatharth.contentplatform.source.anime.transcript.repository.AnimeDubTranscriptRepository;
import com.yatharth.contentplatform.source.anime.transcript.repository.AnimeDubTranscriptWordRepository;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import org.junit.jupiter.api.Test;

import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.Mockito.mock;

class AnimeDubTranscriptPersistenceServiceTests {

    @Test
    void combinesOverlappingCachedWindowsIntoContinuousCoverage() {
        AnimeDubTranscriptPersistenceService service =
                service();

        AnimeDubTranscriptSnapshot first =
                snapshot(
                        0.0,
                        60.0,
                        List.of(
                                word(
                                        0,
                                        "before",
                                        50.0,
                                        50.4,
                                        0.8
                                ),
                                word(
                                        1,
                                        "Miracle",
                                        55.0,
                                        55.5,
                                        0.6
                                )
                        )
                );

        AnimeDubTranscriptSnapshot second =
                snapshot(
                        54.0,
                        114.0,
                        List.of(
                                word(
                                        0,
                                        "Miracle",
                                        55.05,
                                        55.55,
                                        0.9
                                ),
                                word(
                                        1,
                                        "after",
                                        100.0,
                                        100.4,
                                        0.85
                                )
                        )
                );

        AnimeDubTranscriptSnapshot combined =
                service
                        .combineCoveringSnapshots(
                                List.of(
                                        first,
                                        second
                                ),
                                50.0,
                                100.0
                        )
                        .orElseThrow();

        assertThat(
                combined.windowStartTimeSeconds()
        ).isEqualTo(0.0);

        assertThat(
                combined.windowEndTimeSeconds()
        ).isEqualTo(114.0);

        assertThat(combined.words())
                .extracting(
                        SourceDialogueWord::text
                )
                .containsExactly(
                        "before",
                        "Miracle",
                        "after"
                );

        assertThat(
                combined.words()
                        .get(1)
                        .confidence()
        ).isEqualTo(0.9);

        assertThat(combined.words())
                .extracting(
                        SourceDialogueWord::wordIndex
                )
                .containsExactly(
                        0,
                        1,
                        2
                );
    }

    @Test
    void doesNotCombineWindowsWhenCoverageHasGap() {
        AnimeDubTranscriptPersistenceService service =
                service();

        AnimeDubTranscriptSnapshot first =
                snapshot(
                        0.0,
                        60.0,
                        List.of()
                );

        AnimeDubTranscriptSnapshot second =
                snapshot(
                        61.0,
                        120.0,
                        List.of()
                );

        assertThat(
                service.combineCoveringSnapshots(
                        List.of(
                                first,
                                second
                        ),
                        20.0,
                        100.0
                )
        ).isEmpty();
    }

    private AnimeDubTranscriptPersistenceService service() {
        return new AnimeDubTranscriptPersistenceService(
                mock(
                        AnimeDubTranscriptRepository.class
                ),
                mock(
                        AnimeDubTranscriptWordRepository.class
                ),
                mock(
                        SourceContentRepository.class
                )
        );
    }

    private AnimeDubTranscriptSnapshot snapshot(
            double start,
            double end,
            List<SourceDialogueWord> words
    ) {
        return new AnimeDubTranscriptSnapshot(
                85L,
                "source-fingerprint",
                "config-fingerprint",
                start,
                end,
                1,
                "en",
                "WHISPER_X",
                "distil-large-v3",
                "",
                words
        );
    }

    private SourceDialogueWord word(
            int index,
            String text,
            double start,
            double end,
            double confidence
    ) {
        return new SourceDialogueWord(
                index,
                text,
                start,
                end,
                confidence
        );
    }
}