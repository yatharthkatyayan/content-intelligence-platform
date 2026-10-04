package com.yatharth.contentplatform.youtube.controller;

import com.google.api.services.youtube.YouTube;
import com.yatharth.contentplatform.youtube.auth.YouTubeOAuthService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.servlet.view.RedirectView;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/v1/youtube")
@RequiredArgsConstructor
public class YouTubeOAuthController {

    private final YouTubeOAuthService youTubeOAuthService;

    @GetMapping("/oauth/start")
    public Map<String, String> startAuthorization() {
        return Map.of(
                "authorizationUrl",
                youTubeOAuthService.createAuthorizationUrl()
        );
    }

    @GetMapping("/oauth/authorize")
    public RedirectView authorizeInBrowser() {
        return new RedirectView(
                youTubeOAuthService.createAuthorizationUrl()
        );
    }

    @GetMapping("/oauth/callback")
    public String completeAuthorization(
            @RequestParam String code
    ) {
        youTubeOAuthService.authorize(code);

        return "YouTube authorization completed. "
                + "You can close this tab and return to Content Platform.";
    }

    @PostMapping("/oauth/revoke")
    public Map<String, Object> revokeAuthorization() {
        boolean revoked =
                youTubeOAuthService.revokeStoredCredential();

        return Map.of(
                "revoked",
                revoked,
                "message",
                revoked
                        ? "Stored YouTube OAuth grant revoked. Re-authorize with the read-only scopes."
                        : "No stored YouTube OAuth credential was present."
        );
    }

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
