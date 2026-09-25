package com.yatharth.contentplatform.content.anime.moment.creative;

import com.yatharth.contentplatform.source.entity.SourceSegment;
import org.junit.jupiter.api.Test;

import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;

class AnimeSourceWindowBuilderTests {

    private final AnimeSourceWindowBuilder builder = new AnimeSourceWindowBuilder();

    @Test
    void exposesSubtitleFreeFootageBetweenDialogueRunsUsingAbsoluteTimes() {
        List<AnimeSourceWindow> windows = builder.build(List.of(
                segment(1L, 1343, 1355, "His sword was never constant-release."),
                segment(2L, 1370, 1375, "You chipped my Hoffnung!"),
                segment(3L, 1380, 1388, "That should have been impossible."),
                segment(4L, 1398, 1417, "That is the power of The Miracle.")
        ));

        assertThat(windows).extracting(AnimeSourceWindow::type)
                .containsExactly("DIALOGUE_RUN", "VISUAL_GAP", "DIALOGUE_RUN",
                        "VISUAL_GAP", "DIALOGUE_RUN", "VISUAL_GAP", "DIALOGUE_RUN");
        assertThat(windows).filteredOn(window -> "VISUAL_GAP".equals(window.type()))
                .extracting(AnimeSourceWindow::startTimeSeconds,
                        AnimeSourceWindow::endTimeSeconds)
                .containsExactly(
                        org.assertj.core.groups.Tuple.tuple(1355.0, 1370.0),
                        org.assertj.core.groups.Tuple.tuple(1375.0, 1380.0),
                        org.assertj.core.groups.Tuple.tuple(1388.0, 1398.0)
                );
        assertThat(windows.get(1).previousDialogue()).contains("constant-release");
        assertThat(windows.get(1).nextDialogue()).contains("Hoffnung");
    }

    private SourceSegment segment(Long id, int start, int end, String text) {
        SourceSegment segment = new SourceSegment();
        segment.setId(id);
        segment.setStartTimeSeconds(start);
        segment.setEndTimeSeconds(end);
        segment.setText(text);
        return segment;
    }
}
