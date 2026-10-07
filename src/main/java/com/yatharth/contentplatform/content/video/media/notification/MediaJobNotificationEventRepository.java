package com.yatharth.contentplatform.content.video.media.notification;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;

import java.util.Collection;
import java.util.Optional;

public interface MediaJobNotificationEventRepository
        extends JpaRepository<MediaJobNotificationEvent, Long> {

    @Query(
            value = """
                    SELECT *
                    FROM platform_notification_events
                    WHERE delivery_status IN ('PENDING', 'RETRY')
                      AND (
                          next_attempt_at IS NULL
                          OR next_attempt_at <= CURRENT_TIMESTAMP
                      )
                    ORDER BY created_at ASC, id ASC
                    LIMIT 1
                    FOR UPDATE SKIP LOCKED
                    """,
            nativeQuery = true
    )
    Optional<MediaJobNotificationEvent> findNextForDelivery();

    Optional<MediaJobNotificationEvent>
    findFirstBySourceSystemAndTaskIdAndTaskStatus(
            String sourceSystem,
            String taskId,
            String taskStatus
    );

    long countByDeliveryStatus(
            MediaJobNotificationDeliveryStatus deliveryStatus
    );

    Optional<MediaJobNotificationEvent>
    findFirstByDeliveryStatusInOrderByCreatedAtAsc(
            Collection<MediaJobNotificationDeliveryStatus> deliveryStatuses
    );

    Optional<MediaJobNotificationEvent>
    findFirstByDeliveryStatusInOrderByUpdatedAtDesc(
            Collection<MediaJobNotificationDeliveryStatus> deliveryStatuses
    );
}
