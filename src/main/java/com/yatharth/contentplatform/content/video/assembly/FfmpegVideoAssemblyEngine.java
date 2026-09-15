package com.yatharth.contentplatform.content.video.assembly;

import com.yatharth.contentplatform.content.script.entity.Script;
import com.yatharth.contentplatform.content.script.entity.ScriptSourceSegment;
import com.yatharth.contentplatform.content.video.media.DownloadedMedia;
import com.yatharth.contentplatform.content.video.media.MediaProcessingService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Component;

import java.util.List;

@Component
@RequiredArgsConstructor
public class FfmpegVideoAssemblyEngine implements VideoAssemblyEngine {

    private final MediaProcessingService mediaProcessingService;

    @Override
    public VideoAssemblyResult assemble(
            Script script,
            List<ScriptSourceSegment> selectedSegments
    ) {

        if (selectedSegments == null || selectedSegments.isEmpty()) {
            throw new IllegalArgumentException(
                    "Cannot assemble video without selected source segments"
            );
        }

        DownloadedMedia media =
                mediaProcessingService.process(
                        selectedSegments,
                        script.getId()
                );

        return new VideoAssemblyResult(
                media.filePath().toString(),
                media.durationSeconds()
        );
    }
}