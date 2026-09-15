package com.yatharth.contentplatform.source.segmentation;

import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import org.springframework.stereotype.Component;

import java.util.ArrayList;
import java.util.List;

@Component
public class TextSourceSegmenter implements SourceSegmenter {

    private static final int MAX_SEGMENT_LENGTH = 500;

    @Override
    public List<SourceSegment> segment(SourceContent sourceContent) {

        String text = buildText(sourceContent);

        if (text.isBlank()) {
            return List.of();
        }

        List<String> chunks = splitIntoChunks(text);

        List<SourceSegment> segments = new ArrayList<>();

        for (int i = 0; i < chunks.size(); i++) {

            SourceSegment segment = new SourceSegment();

            segment.setSourceContent(sourceContent);
            segment.setSegmentIndex(i);
            segment.setText(chunks.get(i));

            segments.add(segment);
        }

        return segments;
    }

    private String buildText(SourceContent sourceContent) {

        String title = sourceContent.getTitle();
        String description = sourceContent.getDescription();

        StringBuilder text = new StringBuilder();

        if (title != null && !title.isBlank()) {
            text.append(title.trim());
        }

        if (description != null && !description.isBlank()) {

            if (!text.isEmpty()) {
                text.append("\n\n");
            }

            text.append(description.trim());
        }

        return text.toString();
    }

    private List<String> splitIntoChunks(String text) {

        List<String> chunks = new ArrayList<>();

        int start = 0;

        while (start < text.length()) {

            int end = Math.min(
                    start + MAX_SEGMENT_LENGTH,
                    text.length()
            );

            if (end < text.length()) {

                int lastSpace = text.lastIndexOf(' ', end);

                if (lastSpace > start) {
                    end = lastSpace;
                }
            }

            String chunk = text.substring(start, end).trim();

            if (!chunk.isBlank()) {
                chunks.add(chunk);
            }

            start = end;
        }

        return chunks;
    }
}