package com.yatharth.contentplatform.source.anime.intelligence;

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
        name = "anime_episode_intelligence",
        uniqueConstraints = @UniqueConstraint(
                name = "uk_anime_episode_intelligence_identity",
                columnNames = {
                        "source_content_id",
                        "source_fingerprint",
                        "analysis_version",
                        "model"
                }
        )
)
@Getter
@Setter
@NoArgsConstructor
public class AnimeEpisodeIntelligence {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "source_content_id", nullable = false)
    private Long sourceContentId;

    @Column(name = "source_fingerprint", nullable = false, length = 128)
    private String sourceFingerprint;

    @Column(name = "analysis_version", nullable = false, length = 80)
    private String analysisVersion;

    @Column(nullable = false, length = 120)
    private String model;

    @Column(name = "processing_mode", nullable = false, length = 40)
    private String processingMode;

    @Column(name = "episode_duration_seconds", nullable = false)
    private Double episodeDurationSeconds;

    @Column(name = "candidate_count", nullable = false)
    private Integer candidateCount;

    @Column(name = "protected_moment_count", nullable = false)
    private Integer protectedMomentCount;

    @Column(name = "intelligence_json", nullable = false, columnDefinition = "TEXT")
    private String intelligenceJson;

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
