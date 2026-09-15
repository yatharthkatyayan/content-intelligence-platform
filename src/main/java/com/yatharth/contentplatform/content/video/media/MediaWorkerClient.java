package com.yatharth.contentplatform.content.video.media;

import com.yatharth.contentplatform.content.video.config.MediaProperties;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

@Component
@RequiredArgsConstructor
public class MediaWorkerClient {

    private final RestClient.Builder restClientBuilder;
    private final MediaProperties mediaProperties;

    public MediaWorkerResponse assemble(MediaWorkerRequest request) {

        RestClient client = restClientBuilder
                .baseUrl(mediaProperties.getWorker().getBaseUrl())
                .build();

        return client.post()
                .uri("/api/v1/media/assemble")
                .body(request)
                .retrieve()
                .body(MediaWorkerResponse.class);
    }
}