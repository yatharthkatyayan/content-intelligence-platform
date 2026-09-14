package com.yatharth.contentplatform.content.idea.entity;

import com.yatharth.contentplatform.content.entity.ContentCandidate;
import jakarta.persistence.*;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.time.Instant;

@Entity
@Table(name = "content_ideas")
@Getter
@Setter
@NoArgsConstructor
public class ContentIdea {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @OneToOne(fetch = FetchType.LAZY)
    @JoinColumn(
            name = "candidate_id",
            nullable = false,
            unique = true
    )
    private ContentCandidate candidate;

    @Column(nullable = false, length = 500)
    private String title;

    @Column(nullable = false, length = 1000)
    private String hook;

    @Column(nullable = false, length = 2000)
    private String angle;

    @Column(length = 5000)
    private String description;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 30)
    private IdeaStatus status;

    @Column(name = "originality_score")
    private Double originalityScore;

    @Column(name = "audience_fit_score")
    private Double audienceFitScore;

    @Column(name = "transformation_score")
    private Double transformationScore;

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