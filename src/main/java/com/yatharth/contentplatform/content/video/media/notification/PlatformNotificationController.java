package com.yatharth.contentplatform.content.video.media.notification;

import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/v1/notifications")
@RequiredArgsConstructor
public class PlatformNotificationController {

    private final MediaJobNotificationOutboxService outboxService;

    @PostMapping("/events")
    public ResponseEntity<PlatformNotificationResponse> createEvent(
            @RequestBody PlatformNotificationRequest request
    ) {
        MediaJobNotificationEvent event =
                outboxService.recordPlatformEvent(request);

        if (event == null) {
            return ResponseEntity.accepted().body(
                    new PlatformNotificationResponse(
                            null,
                            "DISABLED"
                    )
            );
        }

        return ResponseEntity.accepted().body(
                new PlatformNotificationResponse(
                        event.getId(),
                        event.getDeliveryStatus().name()
                )
        );
    }

    @GetMapping("/status")
    public ResponseEntity<PlatformNotificationStatusResponse> status() {
        return ResponseEntity.ok(outboxService.status());
    }

    @GetMapping("/events/{eventId}")
    public ResponseEntity<PlatformNotificationEventStatusResponse> eventStatus(
            @PathVariable long eventId
    ) {
        return ResponseEntity.ok(outboxService.eventStatus(eventId));
    }
}
