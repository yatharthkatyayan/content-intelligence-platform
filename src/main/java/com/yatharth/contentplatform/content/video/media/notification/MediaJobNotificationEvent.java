package com.yatharth.contentplatform.content.video.media.notification;

import com.yatharth.contentplatform.content.video.media.MediaProcessingJobStatus;
import com.yatharth.contentplatform.content.video.media.MediaProcessingJobType;
import jakarta.persistence.*;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.time.Instant;

@Entity
@Table(
        name = "media_job_notification_events",
        indexes = {
                @Index(
                        name = "idx_media_job_notification_delivery",
                        columnList = "delivery_status, next_attempt_at, created_at"
                ),
                @Index(
                        name = "idx_media_job_notification_media_job",
                        columnList = "media_job_id, created_at"
                )
        }
)
@Getter
@Setter
@NoArgsConstructor
public class MediaJobNotificationEvent {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "media_job_id", nullable = false)
    private Long mediaJobId;

    @Enumerated(EnumType.STRING)
    @Column(name = "job_type", nullable = false, length = 30)
    private MediaProcessingJobType jobType;

    @Column(name = "source_content_id")
    private Long sourceContentId;

    @Column(name = "candidate_key", length = 128)
    private String candidateKey;

    @Enumerated(EnumType.STRING)
    @Column(name = "from_status", length = 20)
    private MediaProcessingJobStatus fromStatus;

    @Enumerated(EnumType.STRING)
    @Column(name = "to_status", nullable = false, length = 20)
    private MediaProcessingJobStatus toStatus;

    @Column(name = "job_retry_count", nullable = false)
    private Integer jobRetryCount;

    @Column(name = "output_file_path", columnDefinition = "TEXT")
    private String outputFilePath;

    private Integer durationSeconds;

    @Column(name = "error_message", columnDefinition = "TEXT")
    private String errorMessage;

    @Enumerated(EnumType.STRING)
    @Column(name = "delivery_status", nullable = false, length = 20)
    private MediaJobNotificationDeliveryStatus deliveryStatus;

    @Column(name = "delivery_attempt_count", nullable = false)
    private Integer deliveryAttemptCount;

    private Instant nextAttemptAt;

    @Column(name = "last_delivery_error", columnDefinition = "TEXT")
    private String lastDeliveryError;

    @Column(nullable = false)
    private Instant occurredAt;

    private Instant deliveredAt;

    @Column(nullable = false)
    private Instant createdAt;

    @Column(nullable = false)
    private Instant updatedAt;

    @PrePersist
    protected void onCreate() {
        Instant now = Instant.now();
        if (occurredAt == null) {
            occurredAt = now;
        }
        if (deliveryStatus == null) {
            deliveryStatus = MediaJobNotificationDeliveryStatus.PENDING;
        }
        if (deliveryAttemptCount == null) {
            deliveryAttemptCount = 0;
        }
        if (jobRetryCount == null) {
            jobRetryCount = 0;
        }
        createdAt = now;
        updatedAt = now;
    }

    @PreUpdate
    protected void onUpdate() {
        updatedAt = Instant.now();
    }
}
