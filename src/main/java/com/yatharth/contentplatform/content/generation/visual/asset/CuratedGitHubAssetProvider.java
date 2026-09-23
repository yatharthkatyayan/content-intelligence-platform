package com.yatharth.contentplatform.content.generation.visual.asset;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Component;

import java.util.Arrays;
import java.util.Comparator;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;

@Slf4j
@Component
@RequiredArgsConstructor
public class CuratedGitHubAssetProvider
        implements VisualAssetProvider {

    private static final Set<String> STOP_WORDS =
            Set.of(
                    "the",
                    "and",
                    "that",
                    "this",
                    "with",
                    "from",
                    "into",
                    "about",
                    "over",
                    "under",
                    "around",
                    "were",
                    "was",
                    "are",
                    "its",
                    "their",
                    "then",
                    "than",
                    "for",
                    "you",
                    "your",
                    "they",
                    "them",
                    "have",
                    "has",
                    "had",
                    "but",
                    "not",
                    "just",
                    "very",
                    "why",
                    "how",
                    "what",
                    "when",
                    "where",
                    "close",
                    "small",
                    "bright",
                    "rich",
                    "stunning",
                    "vibrant"
            );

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

        if (queryTokens.isEmpty()) {
            return List.of();
        }

        List<ScoredAsset> matches =
                curatedAssetRepository
                        .findAllApproved()
                        .stream()
                        .map(
                                asset ->
                                        scoreAsset(
                                                asset,
                                                queryTokens
                                        )
                        )
                        .filter(
                                scored ->
                                        scored.eligible()
                        )
                        .sorted(
                                Comparator
                                        .comparingInt(
                                                ScoredAsset::score
                                        )
                                        .reversed()
                                        .thenComparing(
                                                scored ->
                                                        scored.asset()
                                                                .assetId()
                                        )
                        )
                        .limit(
                                Math.max(
                                        1,
                                        limit
                                )
                        )
                        .toList();

        log.info(
                "[GITHUB-ASSET-PROVIDER] query='{}', meaningfulTokens={}, eligibleMatches={}",
                query,
                queryTokens,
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

    private ScoredAsset scoreAsset(
            VisualAsset asset,
            Set<String> queryTokens
    ) {
        Set<String> descriptionTokens =
                tokenize(
                        asset.description()
                );

        Set<String> tagTokens =
                tokenizeList(
                        asset.tags()
                );

        Set<String> entityTokens =
                tokenizeList(
                        asset.entities()
                );

        int entityMatches =
                countMatches(
                        queryTokens,
                        entityTokens
                );

        int tagMatches =
                countMatches(
                        queryTokens,
                        tagTokens
                );

        int descriptionMatches =
                countMatches(
                        queryTokens,
                        descriptionTokens
                );

        Set<String> allAssetTokens =
                new HashSet<>();

        allAssetTokens.addAll(
                entityTokens
        );

        allAssetTokens.addAll(
                tagTokens
        );

        allAssetTokens.addAll(
                descriptionTokens
        );

        int totalDistinctMatches =
                countMatches(
                        queryTokens,
                        allAssetTokens
                );

        /*
         * Require roughly half of the meaningful query to match.
         *
         * Examples:
         *
         * "red algae water"
         * -> Mars only matching "red" is rejected.
         *
         * "flamingo feathers"
         * -> an asset must match at least one of two terms,
         *    but generic adjective words are already removed above.
         */
        int requiredMatches =
                Math.max(
                        1,
                        (int) Math.ceil(
                                queryTokens.size()
                                        * 0.5
                        )
                );

        boolean enoughCoverage =
                totalDistinctMatches
                        >= requiredMatches;

        /*
         * At least one structured metadata match is strongly preferred.
         * If there is no tag/entity match, require two description matches.
         */
        boolean meaningfulMetadataMatch =
                entityMatches > 0
                        || tagMatches > 0
                        || descriptionMatches >= 2;

        boolean eligible =
                enoughCoverage
                        && meaningfulMetadataMatch;

        int score =
                entityMatches * 10
                        + tagMatches * 6
                        + descriptionMatches * 3;

        if (!eligible
                && score > 0) {

            log.debug(
                    "[GITHUB-ASSET-PROVIDER] Rejected weak match assetId={}, queryTokens={}, totalMatches={}, requiredMatches={}",
                    asset.assetId(),
                    queryTokens,
                    totalDistinctMatches,
                    requiredMatches
            );
        }

        return new ScoredAsset(
                asset,
                score,
                eligible
        );
    }

    private int countMatches(
            Set<String> queryTokens,
            Set<String> assetTokens
    ) {
        int count =
                0;

        for (String token :
                queryTokens) {

            if (assetTokens.contains(
                    token
            )) {

                count++;
            }
        }

        return count;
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
                        ? asset.licenseType()
                        .name()
                        : null,
                null,
                asset.attributionRequired(),
                VisualAssetSourceType.CURATED_GITHUB
        );
    }

    private Set<String> tokenizeList(
            List<String> values
    ) {
        if (values == null
                || values.isEmpty()) {

            return Set.of();
        }

        Set<String> tokens =
                new HashSet<>();

        for (String value :
                values) {

            tokens.addAll(
                    tokenize(
                            value
                    )
            );
        }

        return tokens;
    }

    private Set<String> tokenize(
            String value
    ) {
        if (value == null
                || value.isBlank()) {

            return Set.of();
        }

        Set<String> tokens =
                new HashSet<>();

        Arrays.stream(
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
                .map(
                        String::trim
                )
                .filter(
                        token ->
                                token.length() >= 3
                )
                .filter(
                        token ->
                                !STOP_WORDS.contains(
                                        token
                                )
                )
                .forEach(
                        tokens::add
                );

        return tokens;
    }

    private record ScoredAsset(
            VisualAsset asset,
            int score,
            boolean eligible
    ) {
    }
}