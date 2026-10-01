package com.yatharth.contentplatform.content.anime.moment.editorial;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.PrePersist;
import jakarta.persistence.PreUpdate;
import jakarta.persistence.Table;
import jakarta.persistence.UniqueConstraint;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.time.Instant;

@Entity
@Table(
        name = "anime_moment_hook_editorial_packages",
        uniqueConstraints = @UniqueConstraint(
                name = "uk_anime_moment_hook_editorial_package_identity",
                columnNames = {
                        "source_content_id",
                        "source_fingerprint",
                        "context_fingerprint",
                        "package_version",
                        "model"
                }
        )
)
@Getter
@Setter
@NoArgsConstructor
public class AnimeMomentHookEditorialPackage {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "source_content_id", nullable = false)
    private Long sourceContentId;

    @Column(name = "source_fingerprint", nullable = false, length = 128)
    private String sourceFingerprint;

    @Column(name = "context_fingerprint", nullable = false, length = 128)
    private String contextFingerprint;

    @Column(name = "package_version", nullable = false, length = 80)
    private String packageVersion;

    @Column(nullable = false, length = 120)
    private String model;

    @Column(name = "candidate_count", nullable = false)
    private Integer candidateCount;

    @Column(name = "package_json", nullable = false, columnDefinition = "TEXT")
    private String packageJson;

    @Column(name = "created_at", nullable = false)
    private Instant createdAt;

    @Column(name = "updated_at", nullable = false)
    private Instant updatedAt;

    @PrePersist
    protected void onCreate() {
        Instant now = Instant.now();
        createdAt = now;
        updatedAt = now;
    }

    @PreUpdate
    protected void onUpdate() {
        updatedAt = Instant.now();
    }
}
