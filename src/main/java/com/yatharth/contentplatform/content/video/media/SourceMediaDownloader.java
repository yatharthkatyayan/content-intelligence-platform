package com.yatharth.contentplatform.content.video.media;

import com.yatharth.contentplatform.content.script.entity.ScriptSourceSegment;
import com.yatharth.contentplatform.source.entity.SourceContent;

import java.util.List;

public interface SourceMediaDownloader {

    DownloadedMedia download(
            SourceContent sourceContent,
            List<ScriptSourceSegment> selectedSegments
    );
}