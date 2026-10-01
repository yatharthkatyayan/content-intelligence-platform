package com.yatharth.contentplatform.source.anime.transcript.correction;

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
        name = "anime_dub_transcript_word_corrections",
        uniqueConstraints = @UniqueConstraint(
                name = "uk_anime_transcript_word_correction_identity",
                columnNames = {
                        "source_content_id",
                        "source_fingerprint",
                        "config_fingerprint",
                        "start_time_seconds",
                        "end_time_seconds"
                }
        )
)
@Getter
@Setter
@NoArgsConstructor
public class AnimeDubTranscriptWordCorrection {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "source_content_id", nullable = false)
    private Long sourceContentId;

    @Column(name = "source_fingerprint", nullable = false, length = 128)
    private String sourceFingerprint;

    @Column(name = "config_fingerprint", nullable = false, length = 128)
    private String configFingerprint;

    @Column(name = "start_time_seconds", nullable = false)
    private Double startTimeSeconds;

    @Column(name = "end_time_seconds", nullable = false)
    private Double endTimeSeconds;

    @Column(name = "original_text", nullable = false, length = 500)
    private String originalText;

    @Column(name = "corrected_text", nullable = false, length = 500)
    private String correctedText;

    @Column(name = "correction_confidence")
    private Double correctionConfidence;

    @Column(columnDefinition = "TEXT")
    private String reason;

    @Column(nullable = false, length = 120)
    private String model;

    @Column(name = "created_at", nullable = false, updatable = false)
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
