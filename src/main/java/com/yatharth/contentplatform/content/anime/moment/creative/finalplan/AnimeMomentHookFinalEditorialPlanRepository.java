package com.yatharth.contentplatform.content.anime.moment.creative.finalplan;

import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;

public interface AnimeMomentHookFinalEditorialPlanRepository
        extends JpaRepository<AnimeMomentHookFinalEditorialPlan, Long> {

    Optional<AnimeMomentHookFinalEditorialPlan>
    findBySourceContentIdAndSourceFingerprintAndContextFingerprintAndCandidateKeyAndFinalPlanVersionAndModel(
            Long sourceContentId,
            String sourceFingerprint,
            String contextFingerprint,
            String candidateKey,
            String finalPlanVersion,
            String model
    );

    Optional<AnimeMomentHookFinalEditorialPlan>
    findFirstBySourceContentIdAndSourceFingerprintAndContextFingerprintAndCandidateKeyAndModelOrderByUpdatedAtDesc(
            Long sourceContentId,
            String sourceFingerprint,
            String contextFingerprint,
            String candidateKey,
            String model
    );

    List<AnimeMomentHookFinalEditorialPlan>
    findAllBySourceContentIdAndSourceFingerprintAndContextFingerprintAndFinalPlanVersionAndModelOrderByCandidateKeyAsc(
            Long sourceContentId,
            String sourceFingerprint,
            String contextFingerprint,
            String finalPlanVersion,
            String model
    );
}
