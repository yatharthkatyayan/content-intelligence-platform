package com.yatharth.contentplatform.content.generation.visual.asset;

import java.util.List;

public interface VisualAssetProvider {

    List<VisualAssetCandidate> search(
            String query,
            int limit
    );

    VisualAssetSourceType sourceType();
}