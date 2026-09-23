package com.yatharth.contentplatform.content.generation.visual.asset;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Component;

import java.util.Comparator;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.stream.Collectors;

@Slf4j
@Component
@RequiredArgsConstructor
public class CuratedGitHubAssetProvider
        implements VisualAssetProvider {

    private final CuratedAssetRepository curatedAssetRepository;

    @Override
    public List<VisualAssetCandidate> search(
            String query,
            int limit
    ) {

        if (query == null
                || query.isBlank()) {

            return List.of();
        }

        Set<String> queryTokens =
                tokenize(
                        query
                );

        List<ScoredAsset> matches =
                curatedAssetRepository
                        .findAllApproved()
                        .stream()
                        .map(
                                asset ->
                                        new ScoredAsset(
                                                asset,
                                                score(
                                                        asset,
                                                        queryTokens
                                                )
                                        )
                        )
                        .filter(
                                scored ->
                                        scored.score() > 0
                        )
                        .sorted(
                                Comparator
                                        .comparingInt(
                                                ScoredAsset::score
                                        )
                                        .reversed()
                        )
                        .limit(
                                Math.max(
                                        1,
                                        limit
                                )
                        )
                        .toList();

        log.info(
                "[GITHUB-ASSET-PROVIDER] query='{}', matches={}",
                query,
                matches.size()
        );

        return matches.stream()
                .map(
                        scored ->
                                toCandidate(
                                        scored.asset()
                                )
                )
                .toList();
    }

    @Override
    public VisualAssetSourceType sourceType() {

        return VisualAssetSourceType.CURATED_GITHUB;
    }

    private VisualAssetCandidate toCandidate(
            VisualAsset asset
    ) {

        return new VisualAssetCandidate(
                asset.assetId(),
                asset.url(),
                asset.url(),
                asset.description(),
                asset.tags(),
                asset.entities(),
                asset.sourceUrl(),
                asset.sourceProvider(),
                null,
                asset.licenseType(),
                asset.licenseType() != null
                        ? asset.licenseType().name()
                        : null,
                null,
                asset.attributionRequired(),
                VisualAssetSourceType.CURATED_GITHUB
        );
    }

    private int score(
            VisualAsset asset,
            Set<String> queryTokens
    ) {

        int score =
                0;

        Set<String> description =
                tokenize(
                        asset.description()
                );

        Set<String> tags =
                tokenizeList(
                        asset.tags()
                );

        Set<String> entities =
                tokenizeList(
                        asset.entities()
                );

        for (String queryToken :
                queryTokens) {

            if (entities.contains(
                    queryToken
            )) {

                score += 8;
            }

            if (tags.contains(
                    queryToken
            )) {

                score += 5;
            }

            if (description.contains(
                    queryToken
            )) {

                score += 3;
            }
        }

        return score;
    }

    private Set<String> tokenizeList(
            List<String> values
    ) {

        if (values == null) {
            return Set.of();
        }

        return values.stream()
                .flatMap(
                        value ->
                                tokenize(value)
                                        .stream()
                )
                .collect(
                        Collectors.toSet()
                );
    }

    private Set<String> tokenize(
            String value
    ) {

        if (value == null
                || value.isBlank()) {

            return Set.of();
        }

        return List.of(
                        value
                                .toLowerCase(
                                        Locale.ROOT
                                )
                                .replaceAll(
                                        "[^a-z0-9 ]",
                                        " "
                                )
                                .split(
                                        "\\s+"
                                )
                )
                .stream()
                .filter(
                        token ->
                                token.length() >= 3
                )
                .collect(
                        Collectors.toSet()
                );
    }

    private record ScoredAsset(
            VisualAsset asset,
            int score
    ) {
    }
}