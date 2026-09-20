package com.yatharth.contentplatform.content.video.media;

import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.nio.file.Path;

@Service
@RequiredArgsConstructor
public class MediaProcessingService {

    private final MediaWorkerClient mediaWorkerClient;

    public DownloadedMedia process(
            MediaAssemblyRequest request
    ) {

        if (request.segments() == null
                || request.segments().isEmpty()) {

            throw new IllegalArgumentException(
                    "Cannot process media without selected segments"
            );
        }

        String outputName =
                "script-" + request.scriptId() + ".mp4";

        MediaWorkerRequest workerRequest =
                new MediaWorkerRequest(
                        request.sourceUrl(),
                        request.segments(),
                        outputName
                );

        MediaWorkerResponse response =
                mediaWorkerClient.assemble(
                        workerRequest
                );

        return new DownloadedMedia(
                Path.of(response.filePath()),
                response.durationSeconds()
        );
    }
}