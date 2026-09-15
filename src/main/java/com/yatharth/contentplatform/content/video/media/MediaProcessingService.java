package com.yatharth.contentplatform.content.video.media;

import com.yatharth.contentplatform.content.script.entity.ScriptSourceSegment;
import com.yatharth.contentplatform.source.entity.SourceContent;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.nio.file.Path;
import java.util.List;

@Service
@RequiredArgsConstructor
public class MediaProcessingService {

    private final MediaWorkerClient mediaWorkerClient;

    public DownloadedMedia process(
            List<ScriptSourceSegment> selectedSegments,
            Long scriptId
    ) {

        if (selectedSegments == null || selectedSegments.isEmpty()) {
            throw new IllegalArgumentException(
                    "Cannot process media without selected segments"
            );
        }

        SourceContent sourceContent =
                selectedSegments.getFirst()
                        .getSourceSegment()
                        .getSourceContent();

        List<MediaWorkerSegment> segments = selectedSegments.stream()
                .map(segment -> new MediaWorkerSegment(
                        segment.getSourceSegment().getStartTimeSeconds(),
                        segment.getSourceSegment().getEndTimeSeconds()
                ))
                .toList();

        String outputName = "script-" + scriptId + ".mp4";

        MediaWorkerRequest request = new MediaWorkerRequest(
                sourceContent.getUrl(),
                segments,
                outputName
        );

        MediaWorkerResponse response =
                mediaWorkerClient.assemble(request);

        return new DownloadedMedia(
                Path.of(response.filePath()),
                response.durationSeconds()
        );
    }
}