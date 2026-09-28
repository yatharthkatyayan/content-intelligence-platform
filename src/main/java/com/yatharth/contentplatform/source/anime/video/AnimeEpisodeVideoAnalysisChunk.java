package com.yatharth.contentplatform.source.anime.video;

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
        name = "anime_episode_video_analysis_chunks",
        uniqueConstraints = @UniqueConstraint(
                name = "uk_anime_episode_video_analysis_chunk_identity",
                columnNames = {
                        "source_content_id",
                        "source_fingerprint",
                        "analysis_version",
                        "start_time_seconds",
                        "end_time_seconds"
                }
        )
)
@Getter
@Setter
@NoArgsConstructor
public class AnimeEpisodeVideoAnalysisChunk {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "source_content_id", nullable = false)
    private Long sourceContentId;

    @Column(nullable = false, length = 128)
    private String sourceFingerprint;

    @Column(nullable = false, length = 50)
    private String analysisVersion;

    @Column(nullable = false)
    private Double startTimeSeconds;

    @Column(nullable = false)
    private Double endTimeSeconds;

    @Column(nullable = false)
    private Integer editCount;

    @Column(nullable = false, columnDefinition = "TEXT")
    private String editsJson;

    @Column(nullable = false)
    private Instant createdAt;

    @Column(nullable = false)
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
