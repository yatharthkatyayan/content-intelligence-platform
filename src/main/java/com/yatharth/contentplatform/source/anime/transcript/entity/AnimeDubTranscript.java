package com.yatharth.contentplatform.source.anime.transcript.entity;

import com.yatharth.contentplatform.source.entity.SourceContent;
import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.FetchType;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.PrePersist;
import jakarta.persistence.PreUpdate;
import jakarta.persistence.Table;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.time.Instant;

@Entity
@Table(name = "anime_dub_transcripts")
@Getter
@Setter
@NoArgsConstructor
public class AnimeDubTranscript {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "source_content_id", nullable = false)
    private SourceContent sourceContent;

    @Column(name = "source_fingerprint", nullable = false, length = 128)
    private String sourceFingerprint;

    @Column(name = "config_fingerprint", nullable = false, length = 128)
    private String configFingerprint;

    @Column(name = "window_start_time_seconds")
    private Double windowStartTimeSeconds;

    @Column(name = "window_end_time_seconds")
    private Double windowEndTimeSeconds;

    @Column(name = "audio_stream_index", nullable = false)
    private Integer audioStreamIndex;

    @Column(nullable = false, length = 32)
    private String language;

    @Column(nullable = false, length = 64)
    private String engine;

    @Column(name = "model_name", nullable = false, length = 128)
    private String modelName;

    @Column(name = "transcript_text", nullable = false, columnDefinition = "TEXT")
    private String transcriptText;

    @Column(name = "word_count", nullable = false)
    private Integer wordCount;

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
