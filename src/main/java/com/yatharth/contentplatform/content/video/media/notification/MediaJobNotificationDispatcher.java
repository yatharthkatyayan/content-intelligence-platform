package com.yatharth.contentplatform.content.video.media.notification;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;

import java.time.Instant;
import java.util.List;

@Service
@RequiredArgsConstructor
@Slf4j
public class MediaJobNotificationDispatcher {

    private static final int MAX_DELIVERY_ERROR_LENGTH = 2000;

    private final MediaJobNotificationEventRepository repository;
    private final MediaJobNotificationProperties properties;
    private final List<MediaJobNotificationSender> senders;

    @Scheduled(
            fixedRateString = "$" + "{content.media.notifications.poll-ms:2000}",
            scheduler = "notificationTaskScheduler"
    )
    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void dispatchNext() {
        if (!properties.enabled()) {
            return;
        }

        MediaJobNotificationEvent event =
                repository.findNextForDelivery().orElse(null);

        if (event == null) {
            return;
        }

        MediaJobNotificationSender sender = senderFor(
                properties.provider()
        );

        int attempt = (
                event.getDeliveryAttemptCount() == null
                        ? 0
                        : event.getDeliveryAttemptCount()
        ) + 1;
        event.setDeliveryAttemptCount(attempt);

        try {
            sender.send(event);
            event.setDeliveryStatus(
                    MediaJobNotificationDeliveryStatus.DELIVERED
            );
            event.setDeliveredAt(Instant.now());
            event.setNextAttemptAt(null);
            event.setLastDeliveryError(null);
            repository.save(event);

            log.info(
                    "[MEDIA-NOTIFY] Delivered mediaJobId={} status={} provider={}",
                    event.getMediaJobId(),
                    event.getToStatus(),
                    sender.provider()
            );
        } catch (RuntimeException exception) {
            int maxAttempts = Math.max(1, properties.maxAttempts());
            event.setLastDeliveryError(
                    shorten(exception.getMessage())
            );

            if (attempt >= maxAttempts) {
                event.setDeliveryStatus(
                        MediaJobNotificationDeliveryStatus.FAILED
                );
                event.setNextAttemptAt(null);
            } else {
                event.setDeliveryStatus(
                        MediaJobNotificationDeliveryStatus.RETRY
                );
                long baseDelay = Math.max(
                        1L,
                        properties.baseDelaySeconds()
                );
                long delaySeconds = baseDelay
                        * (1L << Math.min(attempt - 1, 10));
                event.setNextAttemptAt(
                        Instant.now().plusSeconds(delaySeconds)
                );
            }

            repository.save(event);

            log.warn(
                    "[MEDIA-NOTIFY] Delivery failed mediaJobId={} status={} attempt={}/{} error={}",
                    event.getMediaJobId(),
                    event.getToStatus(),
                    attempt,
                    maxAttempts,
                    exception.getMessage()
            );
        }
    }

    private MediaJobNotificationSender senderFor(String provider) {
        String normalized = (
                provider == null || provider.isBlank()
                        ? "telegram"
                        : provider.trim().toLowerCase()
        );

        return senders.stream()
                .filter(sender ->
                        sender.provider().equalsIgnoreCase(normalized)
                )
                .findFirst()
                .orElseThrow(() ->
                        new IllegalStateException(
                                "Unsupported media notification provider: "
                                        + normalized
                        )
                );
    }

    private String shorten(String value) {
        if (value == null) {
            return null;
        }
        if (value.length() <= MAX_DELIVERY_ERROR_LENGTH) {
            return value;
        }
        return value.substring(
                0,
                MAX_DELIVERY_ERROR_LENGTH
        );
    }
}
