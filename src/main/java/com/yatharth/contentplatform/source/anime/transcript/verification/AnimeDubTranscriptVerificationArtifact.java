package com.yatharth.contentplatform.source.anime.transcript.verification;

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
        name = "anime_dub_transcript_verifications",
        uniqueConstraints = @UniqueConstraint(
                name = "uk_anime_dub_transcript_verification_identity",
                columnNames = {
                        "source_content_id",
                        "source_fingerprint",
                        "config_fingerprint",
                        "raw_transcript_fingerprint",
                        "verification_version",
                        "model"
                }
        )
)
@Getter
@Setter
@NoArgsConstructor
public class AnimeDubTranscriptVerificationArtifact {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "source_content_id", nullable = false)
    private Long sourceContentId;

    @Column(name = "source_fingerprint", nullable = false, length = 128)
    private String sourceFingerprint;

    @Column(name = "config_fingerprint", nullable = false, length = 128)
    private String configFingerprint;

    @Column(name = "raw_transcript_fingerprint", nullable = false, length = 128)
    private String rawTranscriptFingerprint;

    @Column(name = "verification_version", nullable = false, length = 80)
    private String verificationVersion;

    @Column(nullable = false, length = 120)
    private String model;

    @Column(nullable = false, length = 40)
    private String status;

    @Column(name = "word_count", nullable = false)
    private Integer wordCount;

    @Column(name = "span_count", nullable = false)
    private Integer spanCount;

    @Column(name = "corrected_span_count", nullable = false)
    private Integer correctedSpanCount;

    @Column(name = "suppressed_span_count", nullable = false)
    private Integer suppressedSpanCount;

    @Column(name = "ambiguous_span_count", nullable = false)
    private Integer ambiguousSpanCount;

    @Column(name = "verified_transcript_fingerprint", length = 128)
    private String verifiedTranscriptFingerprint;

    @Column(name = "verification_json", nullable = false, columnDefinition = "TEXT")
    private String verificationJson;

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
