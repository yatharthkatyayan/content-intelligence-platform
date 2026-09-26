package com.yatharth.contentplatform.source.anime.transcript.repository;

import com.yatharth.contentplatform.source.anime.transcript.entity.AnimeDubTranscriptWord;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;

public interface AnimeDubTranscriptWordRepository
        extends JpaRepository<AnimeDubTranscriptWord, Long> {

    List<AnimeDubTranscriptWord> findByTranscriptIdOrderByWordIndexAsc(Long transcriptId);

    void deleteAllByTranscriptId(Long transcriptId);
}
