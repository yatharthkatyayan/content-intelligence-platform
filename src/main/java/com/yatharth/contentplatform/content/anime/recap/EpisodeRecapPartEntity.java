package com.yatharth.contentplatform.content.anime.recap;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.time.Instant;

@Entity
@Table(name = "episode_recap_parts", uniqueConstraints = {
        @UniqueConstraint(name = "uk_episode_recap_parts_identity", columnNames = {"series_id", "part_number"})
})
@Getter @Setter @NoArgsConstructor
public class EpisodeRecapPartEntity {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    @Column(name = "series_id", nullable = false)
    private Long seriesId;
    @Column(name = "part_number", nullable = false)
    private Integer partNumber;
    @Column(name = "source_start_seconds", nullable = false)
    private Double sourceStartSeconds;
    @Column(name = "source_end_seconds", nullable = false)
    private Double sourceEndSeconds;
    @Column(name = "target_duration_seconds", nullable = false)
    private Integer targetDurationSeconds;
    @Column(nullable = false, length = 500)
    private String title;
    @Column(name = "narration_outline", nullable = false, columnDefinition = "TEXT")
    private String narrationOutline;
    @Column(name = "ending_hook", nullable = false, length = 1000)
    private String endingHook;
    @Column(name = "beat_ids_json", nullable = false, columnDefinition = "TEXT")
    private String beatIdsJson;
    @Column(nullable = false, length = 30)
    private String status = "DRAFT";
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
