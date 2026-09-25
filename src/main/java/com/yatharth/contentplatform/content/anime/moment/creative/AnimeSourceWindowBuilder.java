package com.yatharth.contentplatform.content.anime.moment.creative;

import com.yatharth.contentplatform.source.entity.SourceSegment;
import org.springframework.stereotype.Component;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

@Component
public class AnimeSourceWindowBuilder {

    private static final double CONTIGUOUS_DIALOGUE_GAP_SECONDS = 1.0;
    private static final double MINIMUM_VISUAL_GAP_SECONDS = 0.5;

    public List<AnimeSourceWindow> build(List<SourceSegment> selectedSegments) {
        if (selectedSegments == null || selectedSegments.isEmpty()) {
            throw new IllegalArgumentException("Selected anime segments are required");
        }

        List<SourceSegment> ordered = selectedSegments.stream()
                .filter(segment -> segment.getStartTimeSeconds() != null
                        && segment.getEndTimeSeconds() != null
                        && segment.getEndTimeSeconds() > segment.getStartTimeSeconds())
                .sorted(Comparator.comparing(SourceSegment::getStartTimeSeconds))
                .toList();

        if (ordered.isEmpty()) {
            throw new IllegalArgumentException("Selected anime segments have no usable timestamps");
        }

        List<DialogueRun> dialogueRuns = buildDialogueRuns(ordered);
        List<AnimeSourceWindow> windows = new ArrayList<>();

        for (int index = 0; index < dialogueRuns.size(); index++) {
            DialogueRun current = dialogueRuns.get(index);
            windows.add(dialogueWindow(current));

            if (index + 1 < dialogueRuns.size()) {
                DialogueRun next = dialogueRuns.get(index + 1);
                double gap = next.start() - current.end();
                if (gap >= MINIMUM_VISUAL_GAP_SECONDS) {
                    windows.add(new AnimeSourceWindow(
                            "",
                            "VISUAL_GAP",
                            current.end(),
                            next.start(),
                            List.of(),
                            "NO SUBTITLES",
                            current.transcript(),
                            next.transcript()
                    ));
                }
            }
        }

        List<AnimeSourceWindow> identified = new ArrayList<>(windows.size());
        for (int index = 0; index < windows.size(); index++) {
            AnimeSourceWindow window = windows.get(index);
            identified.add(new AnimeSourceWindow(
                    "W%02d".formatted(index + 1), window.type(),
                    window.startTimeSeconds(), window.endTimeSeconds(),
                    window.segmentIds(), window.transcript(),
                    window.previousDialogue(), window.nextDialogue()
            ));
        }
        return List.copyOf(identified);
    }

    private List<DialogueRun> buildDialogueRuns(List<SourceSegment> ordered) {
        List<DialogueRun> runs = new ArrayList<>();
        for (SourceSegment segment : ordered) {
            double start = segment.getStartTimeSeconds();
            double end = segment.getEndTimeSeconds();
            String text = clean(segment.getText());

            if (!runs.isEmpty() && start - runs.get(runs.size() - 1).end()
                    <= CONTIGUOUS_DIALOGUE_GAP_SECONDS) {
                DialogueRun previous = runs.remove(runs.size() - 1);
                List<Long> ids = new ArrayList<>(previous.segmentIds());
                ids.add(segment.getId());
                runs.add(new DialogueRun(previous.start(), Math.max(previous.end(), end),
                        List.copyOf(ids), join(previous.transcript(), text)));
            } else {
                runs.add(new DialogueRun(start, end, List.of(segment.getId()), text));
            }
        }
        return runs;
    }

    private AnimeSourceWindow dialogueWindow(DialogueRun run) {
        return new AnimeSourceWindow("", "DIALOGUE_RUN", run.start(), run.end(),
                run.segmentIds(), run.transcript(), null, null);
    }

    private String clean(String value) {
        return value == null ? "" : value.trim().replaceAll("\\s+", " ");
    }

    private String join(String first, String second) {
        if (first.isBlank()) return second;
        if (second.isBlank()) return first;
        return first + "\n" + second;
    }

    private record DialogueRun(double start, double end, List<Long> segmentIds, String transcript) {
    }
}
