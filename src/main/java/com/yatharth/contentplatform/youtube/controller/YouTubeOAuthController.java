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
    public Map<String, String> startAuthorization(
            @RequestParam(defaultValue = "false") boolean publication
    ) {
        return Map.of(
                "authorizationUrl",
                youTubeOAuthService.createAuthorizationUrl(publication)
        );
    }

    @GetMapping("/oauth/authorize")
    public RedirectView authorizeInBrowser(
            @RequestParam(defaultValue = "false") boolean publication
    ) {
        return new RedirectView(
                youTubeOAuthService.createAuthorizationUrl(publication)
        );
    }

    @GetMapping("/oauth/callback")
    public String completeAuthorization(
            @RequestParam String code,
            @RequestParam String state
    ) {
        youTubeOAuthService.authorize(code, state);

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
                        ? "Stored YouTube OAuth grant revoked. Re-authorize with the requested scopes."
                        : "No stored YouTube OAuth credential was present."
        );
    }

    @GetMapping("/channels")
    public List<Map<String, String>> ownedChannels() {
        YouTube youtube = youTubeOAuthService.getYouTubeClient();

        try {
            var response = youtube.channels()
                    .list(List.of("snippet"))
                    .setMine(true)
                    .execute();

            if (response.getItems() == null) {
                return List.of();
            }

            return response.getItems().stream()
                    .map(channel -> Map.of(
                            "channelId", channel.getId(),
                            "title",
                            channel.getSnippet() == null
                                    || channel.getSnippet().getTitle() == null
                                    ? ""
                                    : channel.getSnippet().getTitle()
                    ))
                    .toList();
        } catch (Exception exception) {
            throw new IllegalStateException(
                    "YouTube owned-channel lookup failed",
                    exception
            );
        }
    }

    @GetMapping("/oauth/granted-scopes")
    public Map<String, Object> grantedScopes() {
        return youTubeOAuthService.getAuthorizedScopeStatus();
    }

    @GetMapping("/auth/test")
    public Map<String, Object> testAuthentication() {
        List<Map<String, String>> channels = ownedChannels();

        return Map.of(
                "authorized", true,
                "ownedChannels", channels,
                "ownedChannelCount", channels.size()
        );
    }
}
