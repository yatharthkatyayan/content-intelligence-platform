package com.yatharth.contentplatform.source.anime.transcript.service;

import com.yatharth.contentplatform.content.moment.render.SourceDialogueWord;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import com.yatharth.contentplatform.source.repository.SourceSegmentRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Locale;

@Service
@RequiredArgsConstructor
@Slf4j
public class AnimeDubTranscriptSegmentMaterializer {

    private static final double PAUSE_BREAK_SECONDS = 1.25;
    private static final double MAX_SEGMENT_SECONDS = 8.0;
    private static final double MIN_SENTENCE_BREAK_SECONDS = 1.5;
    private static final int MAX_WORDS_PER_SEGMENT = 24;

    private final SourceSegmentRepository sourceSegmentRepository;

    @Transactional
    public List<SourceSegment> ensureSegments(
            SourceContent sourceContent,
            AnimeDubTranscriptSnapshot transcript
    ) {
        if (sourceContent == null || sourceContent.getId() == null) {
            throw new IllegalArgumentException(
                    "Source content is required to materialize anime transcript segments"
            );
        }

        List<SourceSegment> existing = sourceSegmentRepository
                .findBySourceContentIdOrderBySegmentIndexAsc(sourceContent.getId());

        if (!existing.isEmpty()) {
            log.info(
                    "[ANIME-DUB-SEGMENTS] Reusing {} existing source segments. sourceContentId={}",
                    existing.size(),
                    sourceContent.getId()
            );
            return existing;
        }

        if (transcript == null
                || transcript.words() == null
                || transcript.words().isEmpty()) {
            throw new IllegalStateException(
                    "Full-episode WhisperX transcript does not contain aligned words"
            );
        }

        List<SourceDialogueWord> words = transcript.words().stream()
                .filter(word -> word != null)
                .filter(word -> word.text() != null && !word.text().isBlank())
                .filter(word -> Double.isFinite(word.startTimeSeconds()))
                .filter(word -> Double.isFinite(word.endTimeSeconds()))
                .filter(word -> word.endTimeSeconds() > word.startTimeSeconds())
                .sorted(
                        Comparator
                                .comparingDouble(SourceDialogueWord::startTimeSeconds)
                                .thenComparingDouble(SourceDialogueWord::endTimeSeconds)
                )
                .toList();

        if (words.isEmpty()) {
            throw new IllegalStateException(
                    "Full-episode WhisperX transcript contains no usable aligned words"
            );
        }

        List<WordGroup> groups = groupWords(words);
        List<SourceSegment> segments = new ArrayList<>(groups.size());

        for (int index = 0; index < groups.size(); index++) {
            WordGroup group = groups.get(index);

            SourceSegment segment = new SourceSegment();
            segment.setSourceContent(sourceContent);
            segment.setSegmentIndex(index);
            segment.setStartTimeSeconds(
                    Math.max(0, (int) Math.floor(group.startTimeSeconds()))
            );
            segment.setEndTimeSeconds(
                    Math.max(
                            segment.getStartTimeSeconds() + 1,
                            (int) Math.ceil(group.endTimeSeconds())
                    )
            );
            segment.setText(normalizeText(group.words()));
            segments.add(segment);
        }

        List<SourceSegment> persisted = sourceSegmentRepository.saveAll(segments);

        log.info(
                "[ANIME-DUB-SEGMENTS] Materialized {} source segments from WhisperX. sourceContentId={}, alignedWords={}",
                persisted.size(),
                sourceContent.getId(),
                words.size()
        );

        return List.copyOf(persisted);
    }

    List<WordGroup> groupWords(List<SourceDialogueWord> words) {
        List<WordGroup> groups = new ArrayList<>();
        List<SourceDialogueWord> current = new ArrayList<>();
        double currentStart = 0.0;
        double currentEnd = 0.0;

        for (SourceDialogueWord word : words) {
            if (current.isEmpty()) {
                currentStart = word.startTimeSeconds();
                currentEnd = word.endTimeSeconds();
                current.add(word);
            } else {
                double gapSeconds = Math.max(
                        0.0,
                        word.startTimeSeconds() - currentEnd
                );
                double durationWithWord =
                        word.endTimeSeconds() - currentStart;

                boolean breakBefore =
                        gapSeconds >= PAUSE_BREAK_SECONDS
                                || durationWithWord > MAX_SEGMENT_SECONDS
                                || current.size() >= MAX_WORDS_PER_SEGMENT;

                if (breakBefore) {
                    groups.add(new WordGroup(
                            currentStart,
                            currentEnd,
                            List.copyOf(current)
                    ));
                    current = new ArrayList<>();
                    currentStart = word.startTimeSeconds();
                    currentEnd = word.endTimeSeconds();
                }

                current.add(word);
                currentEnd = Math.max(currentEnd, word.endTimeSeconds());
            }

            double currentDuration = currentEnd - currentStart;
            if (currentDuration >= MIN_SENTENCE_BREAK_SECONDS
                    && endsSentence(word.text())) {
                groups.add(new WordGroup(
                        currentStart,
                        currentEnd,
                        List.copyOf(current)
                ));
                current = new ArrayList<>();
            }
        }

        if (!current.isEmpty()) {
            groups.add(new WordGroup(
                    currentStart,
                    currentEnd,
                    List.copyOf(current)
            ));
        }

        return List.copyOf(groups);
    }

    private boolean endsSentence(String text) {
        String normalized = text.trim().toLowerCase(Locale.ROOT);
        return normalized.endsWith(".")
                || normalized.endsWith("?")
                || normalized.endsWith("!");
    }

    private String normalizeText(List<SourceDialogueWord> words) {
        String text = words.stream()
                .map(SourceDialogueWord::text)
                .map(String::trim)
                .filter(value -> !value.isBlank())
                .reduce((left, right) -> left + " " + right)
                .orElse("");

        return text
                .replaceAll("\\s+([,.!?;:])", "$1")
                .replaceAll("([\\(\\[\\{])\\s+", "$1")
                .replaceAll("\\s+([\\)\\]\\}])", "$1")
                .replaceAll("\\s+", " ")
                .trim();
    }

    record WordGroup(
            double startTimeSeconds,
            double endTimeSeconds,
            List<SourceDialogueWord> words
    ) {
    }
}
