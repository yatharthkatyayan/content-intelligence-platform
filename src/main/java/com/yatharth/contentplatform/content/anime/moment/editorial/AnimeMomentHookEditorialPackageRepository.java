package com.yatharth.contentplatform.content.anime.moment.editorial;

import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Optional;

public interface AnimeMomentHookEditorialPackageRepository
        extends JpaRepository<AnimeMomentHookEditorialPackage, Long> {

    Optional<AnimeMomentHookEditorialPackage>
    findBySourceContentIdAndSourceFingerprintAndContextFingerprintAndPackageVersionAndModel(
            Long sourceContentId,
            String sourceFingerprint,
            String contextFingerprint,
            String packageVersion,
            String model
    );
}
