package com.yatharth.contentplatform.source.anime.workflow;

import com.yatharth.contentplatform.source.entity.SourceContent;
import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.EnumType;
import jakarta.persistence.Enumerated;
import jakarta.persistence.FetchType;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.OneToOne;
import jakarta.persistence.PrePersist;
import jakarta.persistence.PreUpdate;
import jakarta.persistence.Table;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.time.Instant;

@Entity
@Table(name = "anime_episode_workflows")
@Getter
@Setter
@NoArgsConstructor
public class AnimeEpisodeWorkflow {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @OneToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "source_content_id", nullable = false, unique = true)
    private SourceContent sourceContent;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 40)
    private AnimeEpisodeWorkflowStatus status;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 50)
    private AnimeEpisodeWorkflowStage stage;

    @Column(nullable = false)
    private Integer retryCount;

    private Instant nextAttemptAt;

    @Column(length = 100)
    private String workerId;

    @Column(columnDefinition = "TEXT")
    private String errorMessage;

    @Column(columnDefinition = "TEXT")
    private String discoveredCandidatesJson;

    private Integer discoveredCandidateCount;

    private Instant startedAt;

    private Instant analysisProxyCompletedAt;

    @Column(length = 128)
    private String analysisProxySourceFingerprint;

    @Column(length = 128)
    private String analysisProxyConfigFingerprint;

    @Column(length = 255)
    private String analysisProxyFileName;

    private Double analysisProxyDurationSeconds;

    private Instant audioCompletedAt;

    private Instant transcriptVerifiedAt;

    private Instant videoCompletedAt;

    private Instant intelligenceCompletedAt;

    @Column(length = 128)
    private String geminiSourceFingerprint;

    @Column(length = 255)
    private String geminiFileName;

    @Column(columnDefinition = "TEXT")
    private String geminiVideoUri;

    @Column(length = 100)
    private String geminiMimeType;

    private Instant geminiAssetUploadedAt;

    private Instant geminiFileExpiresAt;

    private Instant planningCompletedAt;

    private Instant completedAt;

    @Column(nullable = false)
    private Instant createdAt;

    @Column(nullable = false)
    private Instant updatedAt;

    @PrePersist
    protected void onCreate() {
        Instant now = Instant.now();
        createdAt = now;
        updatedAt = now;

        if (status == null) {
            status = AnimeEpisodeWorkflowStatus.QUEUED;
        }
        if (stage == null) {
            stage = AnimeEpisodeWorkflowStage.ANALYSIS_PROXY;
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

