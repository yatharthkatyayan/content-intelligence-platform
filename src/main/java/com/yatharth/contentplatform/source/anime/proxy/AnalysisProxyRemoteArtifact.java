package com.yatharth.contentplatform.source.anime.proxy;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.time.Instant;

@Entity
@Table(name = "analysis_proxy_remote_artifacts")
@Getter
@Setter
@NoArgsConstructor
public class AnalysisProxyRemoteArtifact {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "source_content_id", nullable = false, unique = true)
    private Long sourceContentId;

    @Column(nullable = false, length = 30)
    private String provider;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 20)
    private AnalysisProxyRemoteArtifactStatus status;

    @Column(name = "object_key", columnDefinition = "TEXT")
    private String objectKey;
    @Column(length = 255) private String bucket;
    @Column(name = "size_bytes") private Long sizeBytes;
    @Column(name = "artifact_fingerprint", length = 64) private String artifactFingerprint;
    @Column(name = "uploaded_at") private Instant uploadedAt;
    @Column(name = "expires_at") private Instant expiresAt;
    @Column(name = "remote_deleted_at") private Instant remoteDeletedAt;
    @Column(name = "last_error", columnDefinition = "TEXT") private String lastError;
    @Column(nullable = false) private Instant createdAt;
    @Column(nullable = false) private Instant updatedAt;

    @PrePersist void create() {
        Instant now = Instant.now();
        createdAt = now; updatedAt = now;
    }
    @PreUpdate void update() { updatedAt = Instant.now(); }
}
