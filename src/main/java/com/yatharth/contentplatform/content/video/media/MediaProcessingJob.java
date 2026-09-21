package com.yatharth.contentplatform.content.video.media;

import com.yatharth.contentplatform.content.pipeline.ContentProductionJob;
import jakarta.persistence.*;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.time.Instant;

@Entity
@Table(
        name = "media_processing_jobs",
        indexes = {
                @Index(
                        name = "idx_media_processing_jobs_status_created_at",
                        columnList = "status, created_at"
                ),
                @Index(
                        name = "idx_media_processing_jobs_production_job_id",
                        columnList = "production_job_id"
                ),
                @Index(
                        name = "idx_media_processing_jobs_queue",
                        columnList = "status, next_attempt_at, created_at"
                )
        }
)
@Getter
@Setter
@NoArgsConstructor
public class MediaProcessingJob {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @OneToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(
            name = "production_job_id",
            nullable = false,
            unique = true
    )
    private ContentProductionJob productionJob;

    @Column(nullable = false)
    private Long scriptId;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 20)
    private MediaProcessingJobStatus status;

    @Column(length = 100)
    private String workerId;

    private Instant queuedAt;

    private Instant startedAt;

    private Instant completedAt;

    private Instant nextAttemptAt;

    @Column(nullable = false)
    private Integer retryCount;

    @Column(columnDefinition = "TEXT")
    private String outputFilePath;

    private Integer durationSeconds;

    @Column(columnDefinition = "TEXT")
    private String errorMessage;

    @Column(nullable = false)
    private Instant createdAt;

    @Column(nullable = false)
    private Instant updatedAt;

    @PrePersist
    protected void onCreate() {

        Instant now = Instant.now();

        createdAt = now;
        updatedAt = now;

        if (queuedAt == null) {
            queuedAt = now;
        }

        if (status == null) {
            status = MediaProcessingJobStatus.QUEUED;
        }

        if (retryCount == null) {
            retryCount = 0;
        }
    }

    @PreUpdate
    protected void onUpdate() {
        updatedAt = Instant.now();
    }
}