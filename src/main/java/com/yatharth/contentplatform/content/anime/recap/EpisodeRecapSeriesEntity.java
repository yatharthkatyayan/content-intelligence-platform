package com.yatharth.contentplatform.content.anime.recap;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.time.Instant;

@Entity
@Table(name = "episode_recap_series", uniqueConstraints = {
        @UniqueConstraint(name = "uk_episode_recap_series_identity",
                columnNames = {"source_content_id", "source_fingerprint", "series_revision"})
})
@Getter @Setter @NoArgsConstructor
public class EpisodeRecapSeriesEntity {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    @Column(name = "source_content_id", nullable = false)
    private Long sourceContentId;
    @Column(name = "source_fingerprint", nullable = false, length = 128)
    private String sourceFingerprint;
    @Column(name = "series_revision", nullable = false, length = 64)
    private String seriesRevision;
    @Column(nullable = false, length = 30)
    private String status = "DRAFT";
    @Column(name = "total_parts", nullable = false)
    private Integer totalParts;
    @Column(name = "required_beat_ids_json", nullable = false, columnDefinition = "TEXT")
    private String requiredBeatIdsJson;
    @Column(name = "created_at", nullable = false, updatable = false)
    private Instant createdAt;
    @Column(name = "updated_at", nullable = false)
    private Instant updatedAt;
    @PrePersist
    void create() {
        createdAt = Instant.now();
        updatedAt = createdAt;
    }
    @PreUpdate
    void update() { updatedAt = Instant.now(); }
}
