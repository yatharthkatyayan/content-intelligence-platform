package com.yatharth.contentplatform.content.video.config;

import lombok.Getter;
import lombok.Setter;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.stereotype.Component;

@Getter
@Setter
@Component
@ConfigurationProperties(prefix = "media")
public class MediaProperties {

    private Worker worker = new Worker();

    @Getter
    @Setter
    public static class Worker {

        private String baseUrl;
    }
}