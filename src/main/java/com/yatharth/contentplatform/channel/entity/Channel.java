package com.yatharth.contentplatform.channel.entity;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;
import org.hibernate.annotations.CreationTimestamp;
import org.hibernate.annotations.JdbcTypeCode;
import org.hibernate.annotations.UpdateTimestamp;
import org.hibernate.type.SqlTypes;

import java.time.Instant;
import java.util.List;

@Entity
@Table(name = "channels")
@Getter
@Setter
@NoArgsConstructor
public class Channel {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, length = 100)
    private String name;

    @Column(nullable = false, length = 200)
    private String niche;

    @Column(nullable = false, length = 20)
    private String language;

    @JdbcTypeCode(SqlTypes.JSON)
    @Column(name = "target_countries", columnDefinition = "jsonb")
    private List<String> targetCountries;

    @Enumerated(EnumType.STRING)
    @Column(name = "content_type", nullable = false, length = 30)
    private ContentType contentType;

    @Column(name = "target_duration_seconds", nullable = false)
    private Integer targetDurationSeconds;

    @Column(name = "daily_video_target", nullable = false)
    private Integer dailyVideoTarget;

    @Column(name = "originality_threshold", nullable = false)
    private Integer originalityThreshold;

    @Column(name = "quality_threshold", nullable = false)
    private Integer qualityThreshold;

    @Column(name = "risk_threshold", nullable = false)
    private Integer riskThreshold;

    @Column(nullable = false)
    private Boolean enabled = true;

    @CreationTimestamp
    @Column(name = "created_at", nullable = false, updatable = false)
    private Instant createdAt;

    @UpdateTimestamp
    @Column(name = "updated_at", nullable = false)
    private Instant updatedAt;
}