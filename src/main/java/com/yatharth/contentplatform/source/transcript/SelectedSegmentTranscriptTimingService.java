package com.yatharth.contentplatform.source.transcript;

import com.yatharth.contentplatform.source.entity.SourceSegment;
import org.springframework.stereotype.Service;

import java.util.ArrayList;
import java.util.List;

@Service
public class SelectedSegmentTranscriptTimingService {

    public List<TimedTranscriptSegment> createTimedSegments(
            List<SourceSegment> sourceSegments
    ) {

        if (sourceSegments == null || sourceSegments.isEmpty()) {
            return List.of();
        }

        return sourceSegments.stream()
                .map(this::createTimedSegment)
                .toList();
    }

    private TimedTranscriptSegment createTimedSegment(
            SourceSegment sourceSegment
    ) {

        String text = sourceSegment.getText();

        if (text == null || text.isBlank()) {
            return new TimedTranscriptSegment(
                    sourceSegment.getId(),
                    text,
                    toDouble(sourceSegment.getStartTimeSeconds()),
                    toDouble(sourceSegment.getEndTimeSeconds()),
                    List.of()
            );
        }

        double startTime =
                sourceSegment.getStartTimeSeconds() != null
                        ? sourceSegment.getStartTimeSeconds()
                        : 0.0;

        double endTime =
                sourceSegment.getEndTimeSeconds() != null
                        ? sourceSegment.getEndTimeSeconds()
                        : startTime;

        List<String> words =
                tokenize(text);

        List<TimedTranscriptWord> timedWords =
                distributeTiming(
                        words,
                        startTime,
                        endTime
                );

        return new TimedTranscriptSegment(
                sourceSegment.getId(),
                text,
                startTime,
                endTime,
                timedWords
        );
    }

    private List<TimedTranscriptWord> distributeTiming(
            List<String> words,
            double startTime,
            double endTime
    ) {

        if (words.isEmpty()) {
            return List.of();
        }

        if (endTime <= startTime) {
            return createZeroDurationWords(
                    words,
                    startTime
            );
        }

        int totalCharacters =
                words.stream()
                        .mapToInt(String::length)
                        .sum();

        if (totalCharacters == 0) {
            return createZeroDurationWords(
                    words,
                    startTime
            );
        }

        double totalDuration =
                endTime - startTime;

        List<TimedTranscriptWord> result =
                new ArrayList<>(words.size());

        double currentTime = startTime;

        for (int i = 0; i < words.size(); i++) {

            String word = words.get(i);

            double wordDuration =
                    totalDuration
                            * word.length()
                            / totalCharacters;

            double wordStart = currentTime;

            double wordEnd;

            if (i == words.size() - 1) {
                wordEnd = endTime;
            } else {
                wordEnd =
                        Math.min(
                                endTime,
                                currentTime + wordDuration
                        );
            }

            result.add(
                    new TimedTranscriptWord(
                            i,
                            word,
                            round(wordStart),
                            round(wordEnd)
                    )
            );

            currentTime = wordEnd;
        }

        return result;
    }

    private List<TimedTranscriptWord> createZeroDurationWords(
            List<String> words,
            double timestamp
    ) {

        List<TimedTranscriptWord> result =
                new ArrayList<>(words.size());

        for (int i = 0; i < words.size(); i++) {

            result.add(
                    new TimedTranscriptWord(
                            i,
                            words.get(i),
                            round(timestamp),
                            round(timestamp)
                    )
            );
        }

        return result;
    }

    private List<String> tokenize(String text) {

        String normalized =
                text.trim()
                        .replaceAll("\\s+", " ");

        if (normalized.isBlank()) {
            return List.of();
        }

        return List.of(
                normalized.split(" ")
        );
    }

    private Double toDouble(Integer value) {
        return value == null
                ? null
                : value.doubleValue();
    }

    private double round(double value) {
        return Math.round(value * 100.0) / 100.0;
    }
}