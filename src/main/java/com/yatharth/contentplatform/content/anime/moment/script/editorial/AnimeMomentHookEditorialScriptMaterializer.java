package com.yatharth.contentplatform.content.anime.moment.script.editorial;

import com.yatharth.contentplatform.content.anime.moment.AnimeMomentHookCandidateDefinition;
import com.yatharth.contentplatform.content.anime.moment.script.AnimeMomentHookScript;
import com.yatharth.contentplatform.source.anime.AnimeShortMode;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Objects;

@Service
@RequiredArgsConstructor
@Slf4j
public class AnimeMomentHookEditorialScriptMaterializer {

    private static final String NARRATION = "NARRATION";
    private static final double NATURAL_NARRATION_WORDS_PER_SECOND = 2.5;

    private final AnimeMomentHookEditorialScriptService scriptService;

    public AnimeMomentHookEditorialScriptMaterialization materialize(
            Long sourceContentId,
            AnimeMomentHookCandidateDefinition definition
    ) {
        if (sourceContentId == null) {
            throw new IllegalArgumentException("Source content ID is required");
        }
        if (definition == null || !definition.externalEditorial()) {
            throw new IllegalArgumentException(
                    "External editorial candidate definition is required"
            );
        }
        if (isBlank(definition.candidateKey())) {
            throw new IllegalArgumentException(
                    "External editorial candidateKey is required"
            );
        }

        AnimeMomentHookEditorialScriptResponse response =
                scriptService.getCurrent(
                        sourceContentId,
                        definition.candidateKey()
                );

        requireExact(
                response.candidateKey(),
                definition.candidateKey(),
                "candidateKey"
        );
        requireExact(
                response.sourceFingerprint(),
                definition.sourceFingerprint(),
                "sourceFingerprint"
        );
        requireExact(
                response.contextFingerprint(),
                definition.contextFingerprint(),
                "contextFingerprint"
        );
        requireExact(
                response.model(),
                definition.model(),
                "model"
        );

        AnimeMomentHookEditorialScriptSubmission editorialScript =
                response.script();

        if (editorialScript == null) {
            throw new IllegalStateException(
                    "Current external editorial script payload is missing for candidateKey="
                            + definition.candidateKey()
            );
        }

        List<AnimeMomentHookEditorialScriptSubmission.Beat> orderedBeats =
                new ArrayList<>(
                        editorialScript.beats() == null
                                ? List.of()
                                : editorialScript.beats()
                );
        orderedBeats.sort(
                Comparator.comparingInt(beat ->
                        beat.order() == null
                                ? Integer.MAX_VALUE
                                : beat.order()
                )
        );

        String hook = "";
        String engagementClose = "";
        List<String> narrationBlocks = new ArrayList<>();
        List<String> allNarration = new ArrayList<>();

        for (AnimeMomentHookEditorialScriptSubmission.Beat beat : orderedBeats) {
            if (beat == null || !NARRATION.equals(beat.type())) {
                continue;
            }

            String narrationText = normalizedText(
                    beat.narrationText(),
                    "narrationText"
            );
            allNarration.add(narrationText);

            boolean opening =
                    isBlank(beat.afterAnchorKey())
                            && !isBlank(beat.beforeAnchorKey());

            boolean closing =
                    !isBlank(beat.afterAnchorKey())
                            && isBlank(beat.beforeAnchorKey());

            if (opening) {
                if (!hook.isEmpty()) {
                    throw new IllegalStateException(
                            "External editorial script contains multiple opening narration beats. candidateKey="
                                    + definition.candidateKey()
                    );
                }
                hook = narrationText;
                continue;
            }

            if (closing) {
                if (!engagementClose.isEmpty()) {
                    throw new IllegalStateException(
                            "External editorial script contains multiple closing narration beats. candidateKey="
                                    + definition.candidateKey()
                    );
                }
                engagementClose = narrationText;
                continue;
            }

            narrationBlocks.add(narrationText);
        }

        if (narrationBlocks.size()
                > AnimeShortMode.MOMENT_HOOK.maximumNarrationBlocks()) {
            throw new IllegalStateException(
                    "External editorial script contains "
                            + narrationBlocks.size()
                            + " middle narration blocks, exceeding downstream maximum "
                            + AnimeShortMode.MOMENT_HOOK.maximumNarrationBlocks()
                            + ". candidateKey=" + definition.candidateKey()
            );
        }

        int estimatedNarrationDurationSeconds =
                estimateNarrationDurationSeconds(allNarration);

        if (estimatedNarrationDurationSeconds
                > AnimeShortMode.MOMENT_HOOK.maximumNarrationDurationSeconds()) {
            throw new IllegalStateException(
                    "External editorial script narration exceeds downstream "
                            + AnimeShortMode.MOMENT_HOOK.maximumNarrationDurationSeconds()
                            + " second narration budget. candidateKey="
                            + definition.candidateKey()
                            + ", estimatedSeconds="
                            + estimatedNarrationDurationSeconds
            );
        }

        AnimeMomentHookScript materializedScript =
                new AnimeMomentHookScript(
                        editorialScript.title(),
                        hook,
                        List.copyOf(narrationBlocks),
                        engagementClose,
                        estimatedNarrationDurationSeconds
                );

        log.info(
                "[ANIME-EDITORIAL-SCRIPT] Materialized persisted GPT script. sourceContentId={}, candidateKey={}, openingNarration={}, middleNarrationBlocks={}, closingNarration={}, estimatedNarrationSeconds={}",
                sourceContentId,
                definition.candidateKey(),
                !hook.isEmpty(),
                narrationBlocks.size(),
                !engagementClose.isEmpty(),
                estimatedNarrationDurationSeconds
        );

        return new AnimeMomentHookEditorialScriptMaterialization(
                definition.sourceOrder(),
                definition.candidateKey(),
                response.sourceFingerprint(),
                response.contextFingerprint(),
                response.editorialPackageVersion(),
                response.scriptVersion(),
                response.model(),
                response.targetShortSeconds(),
                materializedScript,
                editorialScript
        );
    }

    private int estimateNarrationDurationSeconds(
            List<String> narrationTexts
    ) {
        int words = narrationTexts.stream()
                .filter(Objects::nonNull)
                .mapToInt(this::wordCount)
                .sum();

        if (words == 0) {
            return 0;
        }

        return Math.max(
                1,
                (int) Math.ceil(
                        words / NATURAL_NARRATION_WORDS_PER_SECOND
                )
        );
    }

    private int wordCount(String text) {
        String normalized = text == null ? "" : text.trim();
        if (normalized.isEmpty()) {
            return 0;
        }
        return normalized.split("\\s+").length;
    }

    private String normalizedText(
            String value,
            String fieldName
    ) {
        if (isBlank(value)) {
            throw new IllegalStateException(
                    "Current external editorial script has blank "
                            + fieldName
            );
        }
        return value.trim();
    }

    private void requireExact(
            String actual,
            String expected,
            String fieldName
    ) {
        if (!Objects.equals(actual, expected)) {
            throw new IllegalStateException(
                    "Current external editorial script "
                            + fieldName
                            + " does not match materialized candidate. expected="
                            + expected
                            + ", actual=" + actual
            );
        }
    }

    private boolean isBlank(String value) {
        return value == null || value.isBlank();
    }
}
