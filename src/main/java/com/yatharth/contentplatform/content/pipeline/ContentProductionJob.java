package com.yatharth.contentplatform.content.pipeline;

import com.yatharth.contentplatform.content.idea.entity.ContentIdea;
import jakarta.persistence.*;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.time.Instant;

@Entity
@Table(
        name = "content_production_jobs",
        uniqueConstraints = {
                @UniqueConstraint(
                        name = "uk_content_production_jobs_idea",
                        columnNames = "idea_id"
                )
        }
)
@Getter
@Setter
@NoArgsConstructor
public class ContentProductionJob {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @OneToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "idea_id", nullable = false)
    private ContentIdea idea;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false)
    private ProductionJobStatus status;

    @Enumerated(EnumType.STRING)
    @Column(name = "current_stage")
    private ProductionStage currentStage;

    @Column(name = "error_message", columnDefinition = "TEXT")
    private String errorMessage;

    @Column(name = "retry_count", nullable = false)
    private Integer retryCount;

    private Instant startedAt;

    private Instant completedAt;

    @Column(nullable = false)
    private Instant createdAt;

    @Column(nullable = false)
    private Instant updatedAt;

    @PrePersist
    protected void onCreate() {
        Instant now = Instant.now();

        createdAt = now;
        updatedAt = now;

        if (status == null) {
            status = ProductionJobStatus.PROCESSING;
        }

        if (retryCount == null) {
            retryCount = 0;
        }
    }

    @PreUpdate
    protected void onUpdate() {
        updatedAt = Instant.now();
    }
}