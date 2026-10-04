package com.yatharth.contentplatform.content.video.media.artifact;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.time.Instant;

@Entity
@Table(
        name = "rendered_short_artifacts",
        uniqueConstraints = @UniqueConstraint(
                name = "uq_rendered_short_artifacts_media_job_id",
                columnNames = "media_job_id"
        ),
        indexes = @Index(
                name = "idx_rendered_short_artifact_delivery",
                columnList = "status, next_attempt_at, created_at"
        )
)
@Getter
@Setter
@NoArgsConstructor
public class RenderedShortArtifact {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "media_job_id", nullable = false, unique = true)
    private Long mediaJobId;

    @Column(nullable = false, length = 30)
    private String provider;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 20)
    private RenderedShortArtifactStatus status;

    @Column(name = "object_key", columnDefinition = "TEXT")
    private String objectKey;

    @Column(length = 255)
    private String bucket;

    @Column(name = "size_bytes")
    private Long sizeBytes;

    @Column(name = "artifact_fingerprint", length = 64)
    private String artifactFingerprint;

    @Column(name = "attempt_count", nullable = false)
    private Integer attemptCount;

    @Column(name = "next_attempt_at")
    private Instant nextAttemptAt;

    @Column(name = "last_error", columnDefinition = "TEXT")
    private String lastError;

    @Column(name = "uploaded_at")
    private Instant uploadedAt;

    @Column(name = "remote_deleted_at")
    private Instant remoteDeletedAt;

    @Column(nullable = false)
    private Instant createdAt;

    @Column(nullable = false)
    private Instant updatedAt;

    @PrePersist
    protected void onCreate() {
        Instant now = Instant.now();
        if (status == null) {
            status = RenderedShortArtifactStatus.PENDING;
        }
        if (attemptCount == null) {
            attemptCount = 0;
        }
        createdAt = now;
        updatedAt = now;
    }

    @PreUpdate
    protected void onUpdate() {
        updatedAt = Instant.now();
    }
}
