package com.yatharth.contentplatform.content.anime.moment.script.editorial;

import com.yatharth.contentplatform.content.anime.moment.AnimeMomentHookCandidateDefinition;
import com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageSubmission;
import com.yatharth.contentplatform.content.anime.moment.story.AnimeMomentHookStoryPlan;
import com.yatharth.contentplatform.content.moment.CandidateMoment;
import org.junit.jupiter.api.Test;

import java.time.Instant;
import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

class AnimeMomentHookEditorialScriptMaterializerTests {

    @Test
    void materializesOpeningMiddleAndClosingNarrationWithoutInventingText() {
        AnimeMomentHookEditorialScriptService scriptService =
                mock(AnimeMomentHookEditorialScriptService.class);

        AnimeMomentHookEditorialScriptSubmission submission =
                new AnimeMomentHookEditorialScriptSubmission(
                        "source",
                        "context",
                        "candidate-1",
                        "Title",
                        "Open with narration",
                        "No spoilers",
                        90,
                        List.of(
                                beat(0, "NARRATION", null, null, "setup", "Open line"),
                                beat(1, "SOURCE_AUDIO", "setup", null, null, null),
                                beat(2, "NARRATION", null, "setup", "payoff", "Middle line"),
                                beat(3, "SOURCE_AUDIO", "payoff", null, null, null),
                                beat(4, "NARRATION", null, "payoff", null, "Close line")
                        ),
                        "Close with narration"
                );

        when(scriptService.getCurrent(86L, "candidate-1"))
                .thenReturn(response(submission));

        AnimeMomentHookEditorialScriptMaterializer materializer =
                new AnimeMomentHookEditorialScriptMaterializer(scriptService);

        AnimeMomentHookEditorialScriptMaterialization result =
                materializer.materialize(
                        86L,
                        definition("candidate-1", "source", "context", "gpt-5.6-sol")
                );

        assertThat(result.script().title()).isEqualTo("Title");
        assertThat(result.script().hook()).isEqualTo("Open line");
        assertThat(result.script().narrationBlocks())
                .containsExactly("Middle line");
        assertThat(result.script().engagementClose())
                .isEqualTo("Close line");
        assertThat(result.script().estimatedNarrationDurationSeconds())
                .isPositive();

        assertThat(result.editorialScript()).isSameAs(submission);
    }

    @Test
    void preservesSourceColdOpenAndSourceCloseAsEmptyLegacyNarrationSlots() {
        AnimeMomentHookEditorialScriptService scriptService =
                mock(AnimeMomentHookEditorialScriptService.class);

        AnimeMomentHookEditorialScriptSubmission submission =
                new AnimeMomentHookEditorialScriptSubmission(
                        "source",
                        "context",
                        "candidate-1",
                        "Title",
                        "Cold open on source",
                        "No spoilers",
                        90,
                        List.of(
                                beat(0, "SOURCE_AUDIO", "setup", null, null, null),
                                beat(1, "NARRATION", null, "setup", "payoff", "Only authored narration"),
                                beat(2, "SOURCE_AUDIO", "payoff", null, null, null)
                        ),
                        "End on source"
                );

        when(scriptService.getCurrent(86L, "candidate-1"))
                .thenReturn(response(submission));

        AnimeMomentHookEditorialScriptMaterializer materializer =
                new AnimeMomentHookEditorialScriptMaterializer(scriptService);

        AnimeMomentHookEditorialScriptMaterialization result =
                materializer.materialize(
                        86L,
                        definition("candidate-1", "source", "context", "gpt-5.6-sol")
                );

        assertThat(result.script().hook()).isEmpty();
        assertThat(result.script().narrationBlocks())
                .containsExactly("Only authored narration");
        assertThat(result.script().engagementClose()).isEmpty();
    }

    @Test
    void rejectsPersistedScriptThatDoesNotMatchMaterializedCandidateContext() {
        AnimeMomentHookEditorialScriptService scriptService =
                mock(AnimeMomentHookEditorialScriptService.class);

        AnimeMomentHookEditorialScriptSubmission submission =
                new AnimeMomentHookEditorialScriptSubmission(
                        "source",
                        "different-context",
                        "candidate-1",
                        "Title",
                        "Opening",
                        "Policy",
                        90,
                        List.of(
                                beat(0, "NARRATION", null, null, "setup", "Narration"),
                                beat(1, "SOURCE_AUDIO", "setup", null, null, null),
                                beat(2, "SOURCE_AUDIO", "payoff", null, null, null)
                        ),
                        "Closing"
                );

        AnimeMomentHookEditorialScriptResponse staleResponse =
                new AnimeMomentHookEditorialScriptResponse(
                        86L,
                        "source",
                        "different-context",
                        "candidate-1",
                        "anime-moment-hook-editorial-v1",
                        AnimeMomentHookEditorialScriptService.SCRIPT_VERSION,
                        "gpt-5.6-sol",
                        90,
                        submission,
                        Instant.now(),
                        Instant.now()
                );

        when(scriptService.getCurrent(86L, "candidate-1"))
                .thenReturn(staleResponse);

        AnimeMomentHookEditorialScriptMaterializer materializer =
                new AnimeMomentHookEditorialScriptMaterializer(scriptService);

        assertThatThrownBy(() ->
                materializer.materialize(
                        86L,
                        definition("candidate-1", "source", "context", "gpt-5.6-sol")
                )
        ).isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("contextFingerprint");
    }

    private AnimeMomentHookEditorialScriptResponse response(
            AnimeMomentHookEditorialScriptSubmission submission
    ) {
        return new AnimeMomentHookEditorialScriptResponse(
                86L,
                "source",
                "context",
                "candidate-1",
                "anime-moment-hook-editorial-v1",
                AnimeMomentHookEditorialScriptService.SCRIPT_VERSION,
                "gpt-5.6-sol",
                submission.targetShortSeconds(),
                submission,
                Instant.now(),
                Instant.now()
        );
    }

    private AnimeMomentHookCandidateDefinition definition(
            String candidateKey,
            String sourceFingerprint,
            String contextFingerprint,
            String model
    ) {
        AnimeMomentHookEditorialPackageSubmission.Candidate editorial =
                new AnimeMomentHookEditorialPackageSubmission.Candidate(
                        candidateKey,
                        "Candidate title",
                        "Candidate hook",
                        0.0,
                        20.0,
                        "Story summary",
                        "HYPE",
                        "Why",
                        90,
                        List.of(
                                new AnimeMomentHookEditorialPackageSubmission.Anchor(
                                        "setup",
                                        "SETUP",
                                        0.0,
                                        5.0,
                                        "Setup",
                                        "REQUIRED",
                                        true,
                                        true
                                ),
                                new AnimeMomentHookEditorialPackageSubmission.Anchor(
                                        "payoff",
                                        "PAYOFF",
                                        10.0,
                                        20.0,
                                        "Payoff",
                                        "REQUIRED",
                                        true,
                                        true
                                )
                        ),
                        List.of(),
                        List.of("setup", "payoff")
                );

        return new AnimeMomentHookCandidateDefinition(
                0,
                candidateKey,
                new CandidateMoment(List.of(1L, 2L), "why", "HYPE", null),
                new AnimeMomentHookStoryPlan(1L, 2L, "Story", List.of()),
                editorial,
                sourceFingerprint,
                contextFingerprint,
                model
        );
    }

    private AnimeMomentHookEditorialScriptSubmission.Beat beat(
            int order,
            String type,
            String anchorKey,
            String afterAnchorKey,
            String beforeAnchorKey,
            String narrationText
    ) {
        return new AnimeMomentHookEditorialScriptSubmission.Beat(
                order,
                type,
                anchorKey,
                afterAnchorKey,
                beforeAnchorKey,
                narrationText,
                "purpose"
        );
    }
}
