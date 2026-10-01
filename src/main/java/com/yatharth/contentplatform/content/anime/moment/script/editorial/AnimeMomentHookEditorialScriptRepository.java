package com.yatharth.contentplatform.content.anime.moment.script.editorial;

import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;

public interface AnimeMomentHookEditorialScriptRepository
        extends JpaRepository<AnimeMomentHookEditorialScript, Long> {

    Optional<AnimeMomentHookEditorialScript>
    findBySourceContentIdAndSourceFingerprintAndContextFingerprintAndCandidateKeyAndScriptVersionAndModel(
            Long sourceContentId,
            String sourceFingerprint,
            String contextFingerprint,
            String candidateKey,
            String scriptVersion,
            String model
    );

    List<AnimeMomentHookEditorialScript>
    findAllBySourceContentIdAndSourceFingerprintAndContextFingerprintAndScriptVersionAndModelOrderByCandidateKeyAsc(
            Long sourceContentId,
            String sourceFingerprint,
            String contextFingerprint,
            String scriptVersion,
            String model
    );
}
