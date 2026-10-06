package com.yatharth.contentplatform.source.anime.transcript.service;

import com.yatharth.contentplatform.content.moment.render.SourceDialogueWord;
import com.yatharth.contentplatform.source.anime.transcript.entity.AnimeDubTranscript;
import com.yatharth.contentplatform.source.anime.transcript.entity.AnimeDubTranscriptWord;
import com.yatharth.contentplatform.source.anime.transcript.repository.AnimeDubTranscriptRepository;
import com.yatharth.contentplatform.source.anime.transcript.repository.AnimeDubTranscriptWordRepository;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import org.junit.jupiter.api.Test;

import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

class AnimeDubTranscriptPersistenceServiceTests {

    @Test
    void timingAuthoritativeLookupIgnoresNewerGroqFullEpisode() {
        AnimeDubTranscriptRepository transcriptRepository =
                mock(AnimeDubTranscriptRepository.class);
        AnimeDubTranscriptWordRepository wordRepository =
                mock(AnimeDubTranscriptWordRepository.class);
        SourceContentRepository sourceContentRepository =
                mock(SourceContentRepository.class);

        AnimeDubTranscriptPersistenceService service =
                new AnimeDubTranscriptPersistenceService(
                        transcriptRepository,
                        wordRepository,
                        sourceContentRepository
                );

        SourceContent source = new SourceContent();
        source.setId(87L);

        AnimeDubTranscript groq = transcript(
                100L,
                source,
                "groq-config",
                "GROQ_WHISPER",
                "whisper-large-v3",
                1
        );
        AnimeDubTranscript local = transcript(
                101L,
                source,
                "whisper-config",
                "WHISPER_X",
                "distil-large-v3",
                1
        );

        AnimeDubTranscriptWord localWord = new AnimeDubTranscriptWord();
        localWord.setTranscript(local);
        localWord.setWordIndex(0);
        localWord.setText("doctor");
        localWord.setStartTimeSeconds(285.982);
        localWord.setEndTimeSeconds(286.483);
        localWord.setConfidence(0.932);

        when(transcriptRepository
                .findBySourceContentIdAndSourceFingerprint(
                        87L,
                        "source-fingerprint"
                ))
                .thenReturn(List.of(groq, local));
        when(wordRepository
                .findByTranscriptIdOrderByWordIndexAsc(101L))
                .thenReturn(List.of(localWord));

        AnimeDubTranscriptSnapshot selected = service
                .findBestFullCoverageForEngine(
                        87L,
                        "source-fingerprint",
                        1435.039,
                        "WHISPER_X"
                )
                .orElseThrow();

        assertThat(selected.engine()).isEqualTo("WHISPER_X");
        assertThat(selected.modelName()).isEqualTo("distil-large-v3");
        assertThat(selected.words())
                .extracting(SourceDialogueWord::text)
                .containsExactly("doctor");
    }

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

    private AnimeDubTranscript transcript(
            long id,
            SourceContent source,
            String configFingerprint,
            String engine,
            String model,
            int wordCount
    ) {
        AnimeDubTranscript transcript = new AnimeDubTranscript();
        transcript.setId(id);
        transcript.setSourceContent(source);
        transcript.setSourceFingerprint("source-fingerprint");
        transcript.setConfigFingerprint(configFingerprint);
        transcript.setWindowStartTimeSeconds(null);
        transcript.setWindowEndTimeSeconds(null);
        transcript.setAudioStreamIndex(1);
        transcript.setLanguage("en");
        transcript.setEngine(engine);
        transcript.setModelName(model);
        transcript.setTranscriptText("");
        transcript.setWordCount(wordCount);
        return transcript;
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