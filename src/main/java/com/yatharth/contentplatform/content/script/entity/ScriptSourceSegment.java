package com.yatharth.contentplatform.content.script.entity;

import com.yatharth.contentplatform.source.entity.SourceSegment;
import jakarta.persistence.*;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.time.Instant;

@Entity
@Table(
        name = "script_source_segments",
        uniqueConstraints = {
                @UniqueConstraint(
                        name = "uk_script_source_segments_order",
                        columnNames = {"script_id", "selection_order"}
                ),
                @UniqueConstraint(
                        name = "uk_script_source_segments_segment",
                        columnNames = {"script_id", "source_segment_id"}
                )
        }
)
@Getter
@Setter
@NoArgsConstructor
public class ScriptSourceSegment {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "script_id", nullable = false)
    private Script script;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "source_segment_id", nullable = false)
    private SourceSegment sourceSegment;

    @Column(name = "selection_order", nullable = false)
    private Integer selectionOrder;

    @Column(name = "relevance_score")
    private Double relevanceScore;

    @Column(nullable = false)
    private Instant createdAt;

    @PrePersist
    protected void onCreate() {
        createdAt = Instant.now();
    }
}