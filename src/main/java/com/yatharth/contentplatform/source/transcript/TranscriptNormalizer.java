package com.yatharth.contentplatform.source.transcript;

import org.springframework.stereotype.Component;

import java.util.ArrayList;
import java.util.List;

@Component
public class TranscriptNormalizer {

    private static final int TARGET_CHUNK_LENGTH = 500;

    public List<NormalizedTranscriptSegment> normalize(
            List<TranscriptSegment> transcript
    ) {

        if (transcript == null || transcript.isEmpty()) {
            return List.of();
        }

        List<NormalizedTranscriptSegment> normalized =
                new ArrayList<>();

        StringBuilder currentText =
                new StringBuilder();

        Integer chunkStart = null;
        Integer chunkEnd = null;

        for (TranscriptSegment segment : transcript) {

            if (segment == null ||
                    segment.text() == null ||
                    segment.text().isBlank()) {
                continue;
            }

            if (chunkStart == null) {
                chunkStart = segment.startTimeSeconds();
            }

            if (!currentText.isEmpty()) {
                currentText.append(" ");
            }

            currentText.append(
                    segment.text().trim()
            );

            chunkEnd =
                    segment.endTimeSeconds();

            if (currentText.length() >=
                    TARGET_CHUNK_LENGTH) {

                normalized.add(
                        createNormalizedSegment(
                                currentText,
                                chunkStart,
                                chunkEnd
                        )
                );

                currentText.setLength(0);
                chunkStart = null;
                chunkEnd = null;
            }
        }

        if (!currentText.isEmpty()) {

            normalized.add(
                    createNormalizedSegment(
                            currentText,
                            chunkStart,
                            chunkEnd
                    )
            );
        }

        return normalized;
    }

    private NormalizedTranscriptSegment createNormalizedSegment(
            StringBuilder text,
            Integer startTimeSeconds,
            Integer endTimeSeconds
    ) {

        return new NormalizedTranscriptSegment(
                text.toString().trim(),
                startTimeSeconds,
                endTimeSeconds,
                List.of()
        );
    }
}