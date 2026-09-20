package com.yatharth.contentplatform.content.video.assembly;

import com.yatharth.contentplatform.content.video.media.DownloadedMedia;
import com.yatharth.contentplatform.content.video.media.MediaAssemblyRequest;
import com.yatharth.contentplatform.content.video.media.MediaProcessingService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Component;

@Component
@RequiredArgsConstructor
public class FfmpegVideoAssemblyEngine
        implements VideoAssemblyEngine {

    private final MediaProcessingService mediaProcessingService;

    @Override
    public VideoAssemblyResult assemble(
            MediaAssemblyRequest request
    ) {

        DownloadedMedia media =
                mediaProcessingService.process(request);

        return new VideoAssemblyResult(
                media.filePath().toString(),
                media.durationSeconds()
        );
    }
}