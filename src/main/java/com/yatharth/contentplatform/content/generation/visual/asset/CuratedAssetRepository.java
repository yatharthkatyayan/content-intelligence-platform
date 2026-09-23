package com.yatharth.contentplatform.content.generation.visual.asset;

import java.util.List;
import java.util.Optional;

public interface CuratedAssetRepository {

    List<VisualAsset> findAllApproved();

    Optional<VisualAsset> findByAssetId(
            String assetId
    );

    void refresh();
}