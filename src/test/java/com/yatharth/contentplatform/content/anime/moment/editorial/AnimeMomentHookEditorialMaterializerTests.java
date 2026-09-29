package com.yatharth.contentplatform.content.anime.moment.editorial;

import com.yatharth.contentplatform.content.anime.moment.AnimeMomentHookCandidateDefinition;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.anime.intelligence.AnimeEpisodeIntelligenceProperties;
import com.yatharth.contentplatform.source.anime.intelligence.AnimeEpisodeIntelligenceProvider;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import org.junit.jupiter.api.Test;

import java.time.Instant;
import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verifyNoInteractions;
import static org.mockito.Mockito.when;

class AnimeMomentHookEditorialMaterializerTests {

    @Test
    void materializesCurrentEditorialCandidateIntoExistingCandidateAndStoryDomains() {
        AnimeMomentHookEditorialPackageService packageService =
                mock(AnimeMomentHookEditorialPackageService.class);

        AnimeMomentHookEditorialPackageSubmission.Candidate candidate =
                new AnimeMomentHookEditorialPackageSubmission.Candidate(
                        "blast-gojo",
                        "Blast and challenge",
                        "The vessel survives the blast.",
                        10.0,
                        40.0,
                        "Attack, reaction and confrontation.",
                        "HYPE",
                        "Action escalates into a character confrontation.",
                        90,
                        List.of(
                                anchor(
                                        "blast",
                                        "ACTION",
                                        10.0,
                                        18.0,
                                        true,
                                        true
                                ),
                                anchor(
                                        "reaction",
                                        "REACTION",
                                        19.0,
                                        24.0,
                                        true,
                                        true
                                ),
                                anchor(
                                        "challenge",
                                        "PAYOFF",
                                        31.0,
                                        40.0,
                                        true,
                                        true
                                )
                        ),
                        List.of(
                                new AnimeMomentHookEditorialPackageSubmission.CompressibleSection(
                                        "reaction",
                                        "challenge",
                                        "Compress the movement into the confrontation."
                                )
                        ),
                        List.of("blast", "reaction", "challenge")
                );

        when(packageService.getCurrent(86L))
                .thenReturn(response(candidate));

        AnimeMomentHookEditorialMaterializer materializer =
                new AnimeMomentHookEditorialMaterializer(
                        packageService,
                        externalProperties()
                );

        List<SourceSegment> segments = List.of(
                segment(100L, 0, 10, 14),
                segment(101L, 1, 14, 18),
                segment(102L, 2, 19, 22),
                segment(103L, 3, 22, 25),
                segment(104L, 4, 25, 29),
                segment(105L, 5, 29, 32),
                segment(106L, 6, 32, 36),
                segment(107L, 7, 36, 40)
        );

        List<AnimeMomentHookCandidateDefinition> result =
                materializer.materialize(86L, segments);

        assertThat(result).hasSize(1);

        AnimeMomentHookCandidateDefinition definition = result.getFirst();

        assertThat(definition.candidateKey()).isEqualTo("blast-gojo");
        assertThat(definition.contextFingerprint()).isEqualTo("context-fingerprint");
        assertThat(definition.candidate().storyAngle()).isEqualTo("HYPE");
        assertThat(definition.candidate().reason())
                .contains("Action escalates");

        assertThat(definition.storyPlan().narrativeStartSegmentId())
                .isEqualTo(100L);
        assertThat(definition.storyPlan().narrativeEndSegmentId())
                .isEqualTo(107L);

        assertThat(definition.storyPlan().beats())
                .extracting(beat -> beat.type())
                .contains("SOURCE_ANCHOR", "COMPRESSIBLE_GAP");

        assertThat(definition.storyPlan().beats())
                .filteredOn(beat -> "SOURCE_ANCHOR".equals(beat.type()))
                .extracting(beat -> beat.editorialIntent())
                .allSatisfy(intent ->
                        assertThat(intent)
                                .contains("preserveOriginalAudio=true")
                                .contains("mustExperience=true")
                );
    }

    @Test
    void adjacentEditorialAnchorsSharingOneRoundedSegmentRemainChronological() {
        AnimeMomentHookEditorialPackageService packageService =
                mock(AnimeMomentHookEditorialPackageService.class);

        AnimeMomentHookEditorialPackageSubmission.Candidate candidate =
                new AnimeMomentHookEditorialPackageSubmission.Candidate(
                        "adjacent",
                        "Adjacent anchors",
                        "hook",
                        0.0,
                        12.0,
                        "story",
                        "HYPE",
                        "why",
                        30,
                        List.of(
                                anchor("first", "ACTION", 0.0, 6.8, true, true),
                                anchor("second", "REACTION", 6.9, 12.0, true, true)
                        ),
                        List.of(),
                        List.of("first", "second")
                );

        when(packageService.getCurrent(86L))
                .thenReturn(response(candidate));

        AnimeMomentHookEditorialMaterializer materializer =
                new AnimeMomentHookEditorialMaterializer(
                        packageService,
                        externalProperties()
                );

        List<AnimeMomentHookCandidateDefinition> result = materializer.materialize(
                86L,
                List.of(
                        segment(1L, 0, 0, 4),
                        segment(2L, 1, 4, 8),
                        segment(3L, 2, 8, 12)
                )
        );

        assertThat(result.getFirst().storyPlan().beats())
                .filteredOn(beat -> "SOURCE_ANCHOR".equals(beat.type()))
                .extracting(beat -> beat.role())
                .containsExactly("ACTION", "REACTION");
    }

    @Test
    void staleCurrentContextIsRejectedByCurrentPackageLookup() {
        AnimeMomentHookEditorialPackageService packageService =
                mock(AnimeMomentHookEditorialPackageService.class);

        when(packageService.getCurrent(86L))
                .thenThrow(new ResourceNotFoundException(
                        "No current Moment Hook editorial package exists"
                ));

        AnimeMomentHookEditorialMaterializer materializer =
                new AnimeMomentHookEditorialMaterializer(
                        packageService,
                        externalProperties()
                );

        assertThatThrownBy(() -> materializer.materialize(
                86L,
                List.of(segment(1L, 0, 0, 5))
        )).isInstanceOf(ResourceNotFoundException.class)
                .hasMessageContaining("No current Moment Hook editorial package");
    }

    @Test
    void geminiModeDoesNotUseExternalEditorial() {
        AnimeMomentHookEditorialPackageService packageService =
                mock(AnimeMomentHookEditorialPackageService.class);

        AnimeMomentHookEditorialMaterializer materializer =
                new AnimeMomentHookEditorialMaterializer(
                        packageService,
                        new AnimeEpisodeIntelligenceProperties(
                                "v1",
                                "agentic",
                                AnimeEpisodeIntelligenceProvider.GEMINI,
                                null
                        )
                );

        assertThat(materializer.usesExternalEditorial()).isFalse();
        verifyNoInteractions(packageService);
    }

    private AnimeMomentHookEditorialPackageResponse response(
            AnimeMomentHookEditorialPackageSubmission.Candidate candidate
    ) {
        return new AnimeMomentHookEditorialPackageResponse(
                86L,
                "source-fingerprint",
                "context-fingerprint",
                AnimeMomentHookEditorialPackageService.PACKAGE_VERSION,
                "gpt-5.6-sol",
                1,
                List.of(candidate),
                Instant.parse("2026-09-29T19:51:12Z"),
                Instant.parse("2026-09-29T19:51:12Z")
        );
    }

    private AnimeMomentHookEditorialPackageSubmission.Anchor anchor(
            String key,
            String role,
            double start,
            double end,
            boolean preserveAudio,
            boolean mustExperience
    ) {
        return new AnimeMomentHookEditorialPackageSubmission.Anchor(
                key,
                role,
                start,
                end,
                key + " description",
                "REQUIRED",
                preserveAudio,
                mustExperience
        );
    }

    private AnimeEpisodeIntelligenceProperties externalProperties() {
        return new AnimeEpisodeIntelligenceProperties(
                "v1",
                "agentic",
                AnimeEpisodeIntelligenceProvider.EXTERNAL,
                "gpt-5.6-sol"
        );
    }

    private SourceSegment segment(
            long id,
            int index,
            int start,
            int end
    ) {
        SourceSegment segment = new SourceSegment();
        segment.setId(id);
        segment.setSegmentIndex(index);
        segment.setStartTimeSeconds(start);
        segment.setEndTimeSeconds(end);
        segment.setText("segment " + id);
        return segment;
    }
}
