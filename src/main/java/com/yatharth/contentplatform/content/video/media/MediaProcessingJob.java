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
                ),
                @Index(
                        name = "idx_media_processing_jobs_source_content_id",
                        columnList = "source_content_id"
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

    @OneToOne(fetch = FetchType.LAZY)
    @JoinColumn(
            name = "production_job_id",
            unique = true
    )
    private ContentProductionJob productionJob;

    private Long scriptId;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 30)
    private MediaProcessingJobType jobType;

    @Column(name = "source_content_id")
    private Long sourceContentId;

    @Column(length = 128)
    private String candidateKey;

    @Column(name = "render_revision", length = 64)
    private String renderRevision;

    private Integer candidateIndex;

    @Column(columnDefinition = "TEXT")
    private String creativeRenderRequestJson;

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

        if (jobType == null) {
            jobType = MediaProcessingJobType.STANDARD_ASSEMBLY;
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
