package com.yatharth.contentplatform.content.video.media.artifact;

import java.net.URI;
import java.nio.file.Path;
import java.time.Duration;

public interface RenderedShortStorage {

    String provider();

    RenderedShortUploadResult upload(
            Long mediaJobId,
            Path localFile
    );

    URI presignGet(
            String bucket,
            String objectKey,
            Duration lifetime
    );

    void delete(
            String bucket,
            String objectKey
    );
}
