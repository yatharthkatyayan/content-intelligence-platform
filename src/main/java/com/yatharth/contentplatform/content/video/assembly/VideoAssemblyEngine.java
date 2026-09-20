package com.yatharth.contentplatform.content.video.assembly;

import com.yatharth.contentplatform.content.video.media.MediaAssemblyRequest;

public interface VideoAssemblyEngine {

    VideoAssemblyResult assemble(
            MediaAssemblyRequest request
    );
}