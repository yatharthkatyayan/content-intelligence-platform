package com.yatharth.contentplatform.content.entity;

import com.yatharth.contentplatform.source.entity.SourceContent;
import jakarta.persistence.*;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.time.Instant;

@Entity
@Table(
        name = "content_candidates",
        indexes = {
                @Index(name = "idx_candidate_status", columnList = "status"),
                @Index(name = "idx_candidate_score", columnList = "opportunity_score")
        }
)
@Getter
@Setter
@NoArgsConstructor
public class ContentCandidate {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "source_content_id", nullable = false)
    private SourceContent sourceContent;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 30)
    private CandidateStatus status;

    @Column(name = "virality_score")
    private Double viralityScore;

    @Column(name = "audience_fit_score")
    private Double audienceFitScore;

    @Column(name = "freshness_score")
    private Double freshnessScore;

    @Column(name = "topic_relevance_score")
    private Double topicRelevanceScore;

    @Column(name = "transformation_potential_score")
    private Double transformationPotentialScore;

    @Column(name = "novelty_score")
    private Double noveltyScore;

    @Column(name = "risk_penalty")
    private Double riskPenalty;

    @Column(name = "opportunity_score")
    private Double opportunityScore;

    @Column(name = "analyzed_at")
    private Instant analyzedAt;

    @Column(name = "created_at", nullable = false)
    private Instant createdAt;

    @PrePersist
    void onCreate() {
        createdAt = Instant.now();
    }
}