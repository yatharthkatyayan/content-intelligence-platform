package com.yatharth.contentplatform.source.anime.transcript.entity;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.FetchType;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.Table;
import jakarta.persistence.UniqueConstraint;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

@Entity
@Table(
        name = "anime_dub_transcript_words",
        uniqueConstraints = {
                @UniqueConstraint(
                        name = "uk_anime_dub_transcript_words_index",
                        columnNames = {"transcript_id", "word_index"}
                )
        }
)
@Getter
@Setter
@NoArgsConstructor
public class AnimeDubTranscriptWord {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "transcript_id", nullable = false)
    private AnimeDubTranscript transcript;

    @Column(name = "word_index", nullable = false)
    private Integer wordIndex;

    @Column(nullable = false, length = 500)
    private String text;

    @Column(name = "start_time_seconds", nullable = false)
    private Double startTimeSeconds;

    @Column(name = "end_time_seconds", nullable = false)
    private Double endTimeSeconds;

    @Column
    private Double confidence;
}
