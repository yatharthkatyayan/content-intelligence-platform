package com.yatharth.contentplatform.youtube.controller;

import com.google.api.services.youtube.YouTube;
import com.yatharth.contentplatform.youtube.auth.YouTubeOAuthService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api/v1/youtube")
@RequiredArgsConstructor
public class YouTubeOAuthController {

    private final YouTubeOAuthService youTubeOAuthService;

    @GetMapping("/auth/test")
    public String testAuthentication() {

        YouTube youtube =
                youTubeOAuthService.getYouTubeClient();

        try {

            YouTube.Channels.List request =
                    youtube.channels()
                            .list(List.of("snippet"))
                            .setMine(true);

            var response = request.execute();

            if (response.getItems() == null
                    || response.getItems().isEmpty()) {

                return "YouTube OAuth succeeded, but no channel was found.";
            }

            var channel =
                    response.getItems().getFirst();

            return "YouTube OAuth successful. Channel: "
                    + channel.getSnippet().getTitle();

        } catch (Exception exception) {

            throw new IllegalStateException(
                    "YouTube API authentication test failed",
                    exception
            );
        }
    }
}