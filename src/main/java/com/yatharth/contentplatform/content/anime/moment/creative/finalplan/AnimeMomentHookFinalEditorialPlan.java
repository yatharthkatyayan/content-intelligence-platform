package com.yatharth.contentplatform.content.anime.moment.creative.finalplan;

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
        name = "anime_moment_hook_final_editorial_plans",
        uniqueConstraints = @UniqueConstraint(
                name = "uk_anime_moment_hook_final_editorial_plan_identity",
                columnNames = {
                        "source_content_id",
                        "source_fingerprint",
                        "context_fingerprint",
                        "candidate_key",
                        "final_plan_version",
                        "model"
                }
        )
)
@Getter
@Setter
@NoArgsConstructor
public class AnimeMomentHookFinalEditorialPlan {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "source_content_id", nullable = false)
    private Long sourceContentId;

    @Column(name = "source_fingerprint", nullable = false, length = 128)
    private String sourceFingerprint;

    @Column(name = "context_fingerprint", nullable = false, length = 128)
    private String contextFingerprint;

    @Column(name = "candidate_key", nullable = false, length = 120)
    private String candidateKey;

    @Column(name = "editorial_package_version", nullable = false, length = 80)
    private String editorialPackageVersion;

    @Column(name = "script_version", nullable = false, length = 80)
    private String scriptVersion;

    @Column(name = "final_plan_version", nullable = false, length = 80)
    private String finalPlanVersion;

    @Column(nullable = false, length = 120)
    private String model;

    @Column(name = "candidate_fingerprint", nullable = false, length = 128)
    private String candidateFingerprint;

    @Column(name = "script_fingerprint", nullable = false, length = 128)
    private String scriptFingerprint;

    @Column(name = "target_short_seconds", nullable = false)
    private Integer targetShortSeconds;

    @Column(name = "story_start_seconds", nullable = false)
    private Double storyStartSeconds;

    @Column(name = "story_end_seconds", nullable = false)
    private Double storyEndSeconds;

    @Column(name = "plan_json", nullable = false, columnDefinition = "TEXT")
    private String planJson;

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
