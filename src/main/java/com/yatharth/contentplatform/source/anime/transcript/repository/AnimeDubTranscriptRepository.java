package com.yatharth.contentplatform.source.anime.transcript.repository;

import com.yatharth.contentplatform.source.anime.transcript.entity.AnimeDubTranscript;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;

public interface AnimeDubTranscriptRepository
        extends JpaRepository<AnimeDubTranscript, Long> {

    List<AnimeDubTranscript> findBySourceContentIdAndSourceFingerprintAndConfigFingerprint(
            Long sourceContentId,
            String sourceFingerprint,
            String configFingerprint
    );

    List<AnimeDubTranscript> findBySourceContentIdAndSourceFingerprint(
            Long sourceContentId,
            String sourceFingerprint
    );
}
