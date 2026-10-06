package com.yatharth.contentplatform.source.anime.transcript.service;

import com.yatharth.contentplatform.content.moment.render.SourceDialogueWord;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import com.yatharth.contentplatform.source.repository.SourceSegmentRepository;
import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.anyList;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

class AnimeDubTranscriptSegmentMaterializerTests {

    @Test
    void groupsWhisperWordsIntoReadableSourceSegments() {
        SourceSegmentRepository repository = mock(SourceSegmentRepository.class);
        when(repository.findBySourceContentIdOrderBySegmentIndexAsc(91L))
                .thenReturn(List.of());
        when(repository.saveAll(anyList())).thenAnswer(invocation -> invocation.getArgument(0));

        AnimeDubTranscriptSegmentMaterializer materializer =
                new AnimeDubTranscriptSegmentMaterializer(repository);

        SourceContent content = new SourceContent();
        content.setId(91L);

        AnimeDubTranscriptSnapshot transcript = snapshot(List.of(
                word(0, "Gojo", 0.2, 0.6),
                word(1, "is", 0.7, 0.9),
                word(2, "late.", 1.0, 1.5),
                word(3, "Again", 3.2, 3.6),
                word(4, "today!", 3.7, 4.2)
        ));

        List<SourceSegment> segments = materializer.ensureSegments(content, transcript);

        assertThat(segments).hasSize(2);
        assertThat(segments.get(0).getSegmentIndex()).isEqualTo(0);
        assertThat(segments.get(0).getStartTimeSeconds()).isEqualTo(0);
        assertThat(segments.get(0).getEndTimeSeconds()).isEqualTo(2);
        assertThat(segments.get(0).getText()).isEqualTo("Gojo is late.");
        assertThat(segments.get(1).getText()).isEqualTo("Again today!");
    }

    @Test
    void reusesSubtitleSegmentsWhenEpisodeAlreadyHasThem() {
        SourceSegmentRepository repository = mock(SourceSegmentRepository.class);
        SourceSegment existing = new SourceSegment();
        existing.setSegmentIndex(0);
        existing.setText("existing subtitle cue");
        when(repository.findBySourceContentIdOrderBySegmentIndexAsc(85L))
                .thenReturn(List.of(existing));

        AnimeDubTranscriptSegmentMaterializer materializer =
                new AnimeDubTranscriptSegmentMaterializer(repository);

        SourceContent content = new SourceContent();
        content.setId(85L);

        List<SourceSegment> result = materializer.ensureSegments(
                content,
                snapshot(List.of(word(0, "ignored", 0.0, 0.4)))
        );

        assertThat(result).containsExactly(existing);
        verify(repository, never()).saveAll(anyList());
    }

    @Test
    void replacesSparseSignsOnlySegmentsWithWhisperDialogue() {
        SourceSegmentRepository repository = mock(SourceSegmentRepository.class);
        SourceSegment sign = new SourceSegment();
        sign.setSegmentIndex(0);
        sign.setText("DEAD OR ALIVE");
        when(repository.findBySourceContentIdOrderBySegmentIndexAsc(94L))
                .thenReturn(List.of(sign));
        when(repository.saveAll(anyList())).thenAnswer(invocation -> invocation.getArgument(0));

        AnimeDubTranscriptSegmentMaterializer materializer =
                new AnimeDubTranscriptSegmentMaterializer(repository);

        SourceContent content = new SourceContent();
        content.setId(94L);

        List<SourceSegment> result = materializer.ensureSegments(
                content,
                snapshot(List.of(
                        word(0, "Riko", 0.0, 0.2),
                        word(1, "has", 0.3, 0.5),
                        word(2, "music", 0.6, 0.9),
                        word(3, "this", 1.0, 1.2),
                        word(4, "period.", 1.3, 1.8),
                        word(5, "Go", 3.0, 3.2),
                        word(6, "find", 3.3, 3.5),
                        word(7, "her", 3.6, 3.8),
                        word(8, "right", 3.9, 4.1),
                        word(9, "now.", 4.2, 4.6)
                ))
        );

        assertThat(result).isNotEmpty();
        assertThat(result)
                .extracting(SourceSegment::getText)
                .anyMatch(text -> text.contains("Riko has music this period."));
        verify(repository).deleteAllInBatch(List.of(sign));
        verify(repository).saveAll(anyList());
    }

    private AnimeDubTranscriptSnapshot snapshot(List<SourceDialogueWord> words) {
        return new AnimeDubTranscriptSnapshot(
                91L,
                "source",
                "config",
                0.0,
                10.0,
                1,
                "en",
                "WHISPER_X",
                "large-v3",
                "",
                new ArrayList<>(words)
        );
    }

    private SourceDialogueWord word(
            int index,
            String text,
            double start,
            double end
    ) {
        return new SourceDialogueWord(index, text, start, end, 0.95);
    }
}
