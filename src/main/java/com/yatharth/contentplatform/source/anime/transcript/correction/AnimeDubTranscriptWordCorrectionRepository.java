package com.yatharth.contentplatform.source.anime.transcript.correction;

import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;

public interface AnimeDubTranscriptWordCorrectionRepository
        extends JpaRepository<AnimeDubTranscriptWordCorrection, Long> {

    List<AnimeDubTranscriptWordCorrection>
    findBySourceContentIdAndSourceFingerprintAndConfigFingerprintOrderByStartTimeSecondsAsc(
            Long sourceContentId,
            String sourceFingerprint,
            String configFingerprint
    );

    Optional<AnimeDubTranscriptWordCorrection>
    findBySourceContentIdAndSourceFingerprintAndConfigFingerprintAndStartTimeSecondsAndEndTimeSeconds(
            Long sourceContentId,
            String sourceFingerprint,
            String configFingerprint,
            Double startTimeSeconds,
            Double endTimeSeconds
    );
}
