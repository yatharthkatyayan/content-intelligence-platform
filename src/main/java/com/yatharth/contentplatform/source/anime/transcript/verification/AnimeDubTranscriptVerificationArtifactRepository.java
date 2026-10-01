package com.yatharth.contentplatform.source.anime.transcript.verification;

import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Optional;

public interface AnimeDubTranscriptVerificationArtifactRepository
        extends JpaRepository<AnimeDubTranscriptVerificationArtifact, Long> {

    Optional<AnimeDubTranscriptVerificationArtifact>
    findBySourceContentIdAndSourceFingerprintAndConfigFingerprintAndRawTranscriptFingerprintAndVerificationVersionAndModel(
            Long sourceContentId,
            String sourceFingerprint,
            String configFingerprint,
            String rawTranscriptFingerprint,
            String verificationVersion,
            String model
    );
}
