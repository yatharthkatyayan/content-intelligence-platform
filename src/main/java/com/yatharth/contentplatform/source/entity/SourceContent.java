package com.yatharth.contentplatform.source.entity;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;
import org.hibernate.annotations.CreationTimestamp;

import java.time.Instant;

@Entity
@Table(
        name = "source_contents",
        uniqueConstraints = {
                @UniqueConstraint(
                        name = "uk_source_external_id",
                        columnNames = {"source_id", "external_id"}
                )
        },
        indexes = {
                @Index(name = "idx_source_content_published_at", columnList = "published_at"),
                @Index(name = "idx_source_content_source_id", columnList = "source_id")
        }
)
@Getter
@Setter
@NoArgsConstructor
public class SourceContent {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "source_id", nullable = false)
    private Source source;

    @Column(name = "external_id", nullable = false, length = 500)
    private String externalId;

    @Column(nullable = false, length = 1000)
    private String title;

    @Column(length = 5000)
    private String description;

    @Column(nullable = false, length = 2000)
    private String url;

    @Column(name = "thumbnail_url", length = 2000)
    private String thumbnailUrl;

    @Column(name = "author_name", length = 500)
    private String authorName;

    @Column(name = "published_at")
    private Instant publishedAt;

    @Column(name = "duration_seconds")
    private Integer durationSeconds;

    @Column(name = "view_count")
    private Long viewCount;

    @Column(name = "like_count")
    private Long likeCount;

    @Column(name = "comment_count")
    private Long commentCount;

    @CreationTimestamp
    @Column(name = "discovered_at", nullable = false, updatable = false)
    private Instant discoveredAt;
}