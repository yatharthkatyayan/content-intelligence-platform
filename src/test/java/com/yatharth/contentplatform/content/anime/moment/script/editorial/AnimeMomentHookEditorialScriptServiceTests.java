package com.yatharth.contentplatform.content.anime.moment.script.editorial;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageResponse;
import com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageService;
import com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageSubmission;
import com.yatharth.contentplatform.source.anime.intelligence.AnimeEpisodeIntelligenceProperties;
import com.yatharth.contentplatform.source.anime.intelligence.AnimeEpisodeIntelligenceProvider;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentCaptor;

import java.time.Instant;
import java.util.List;
import java.util.Optional;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

class AnimeMomentHookEditorialScriptServiceTests {

    @Test
    void acceptsCurrentCandidateScriptAndPersistsIt() {
        Fixture fixture = fixture(Optional.empty());

        AnimeMomentHookEditorialScriptResponse response = fixture.service.submit(
                86L,
                validScript()
        );

        assertThat(response.sourceContentId()).isEqualTo(86L);
        assertThat(response.candidateKey()).isEqualTo("candidate-1");
        assertThat(response.contextFingerprint()).isEqualTo("context-fingerprint");
        assertThat(response.editorialPackageVersion())
                .isEqualTo(AnimeMomentHookEditorialPackageService.PACKAGE_VERSION);
        assertThat(response.scriptVersion())
                .isEqualTo(AnimeMomentHookEditorialScriptService.SCRIPT_VERSION);
        assertThat(response.model()).isEqualTo("gpt-5.6-sol");
        assertThat(response.targetShortSeconds()).isEqualTo(110);
        assertThat(response.script().beats()).hasSize(5);

        verify(fixture.scriptRepository).saveAndFlush(any());
    }

    @Test
    void updatesExistingScriptForSameCurrentIdentity() {
        AnimeMomentHookEditorialScript existing = new AnimeMomentHookEditorialScript();
        existing.setId(44L);
        existing.setCreatedAt(Instant.parse("2026-09-30T00:00:00Z"));

        Fixture fixture = fixture(Optional.of(existing));

        fixture.service.submit(86L, validScript());

        ArgumentCaptor<AnimeMomentHookEditorialScript> captor =
                ArgumentCaptor.forClass(AnimeMomentHookEditorialScript.class);
        verify(fixture.scriptRepository).saveAndFlush(captor.capture());

        assertThat(captor.getValue()).isSameAs(existing);
        assertThat(captor.getValue().getCandidateKey()).isEqualTo("candidate-1");
        assertThat(captor.getValue().getScriptVersion())
                .isEqualTo(AnimeMomentHookEditorialScriptService.SCRIPT_VERSION);
    }

    @Test
    void rejectsScriptGeneratedFromStaleEditorialContext() {
        Fixture fixture = fixture(Optional.empty());

        AnimeMomentHookEditorialScriptSubmission valid = validScript();
        AnimeMomentHookEditorialScriptSubmission stale =
                new AnimeMomentHookEditorialScriptSubmission(
                        valid.sourceFingerprint(),
                        "old-context",
                        valid.candidateKey(),
                        valid.title(),
                        valid.openingStrategy(),
                        valid.spoilerPolicy(),
                        valid.targetShortSeconds(),
                        valid.beats(),
                        valid.closingStrategy()
                );

        assertThatThrownBy(() -> fixture.service.submit(86L, stale))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("contextFingerprint");
    }

    @Test
    void requiresEveryProtectedAnchorToAppearAsSourceAudio() {
        Fixture fixture = fixture(Optional.empty());

        AnimeMomentHookEditorialScriptSubmission valid = validScript();

        AnimeMomentHookEditorialScriptSubmission.Beat closingBeat =
                valid.beats().get(4);

        List<AnimeMomentHookEditorialScriptSubmission.Beat> beatsWithoutPayoff =
                List.of(
                        valid.beats().get(0),
                        valid.beats().get(1),
                        valid.beats().get(2),
                        new AnimeMomentHookEditorialScriptSubmission.Beat(
                                3,
                                closingBeat.type(),
                                closingBeat.anchorKey(),
                                closingBeat.afterAnchorKey(),
                                closingBeat.beforeAnchorKey(),
                                closingBeat.narrationText(),
                                closingBeat.storyPurpose()
                        )
                );

        AnimeMomentHookEditorialScriptSubmission invalid =
                new AnimeMomentHookEditorialScriptSubmission(
                        valid.sourceFingerprint(),
                        valid.contextFingerprint(),
                        valid.candidateKey(),
                        valid.title(),
                        valid.openingStrategy(),
                        valid.spoilerPolicy(),
                        valid.targetShortSeconds(),
                        beatsWithoutPayoff,
                        valid.closingStrategy()
                );

        assertThatThrownBy(() -> fixture.service.submit(86L, invalid))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("missingAnchorKey=payoff");
    }

    @Test
    void rejectsNarrationBetweenAnchorsWithoutDeclaredCompressibleGap() {
        Fixture fixture = fixture(Optional.empty());

        AnimeMomentHookEditorialScriptSubmission valid = validScript();
        AnimeMomentHookEditorialScriptSubmission.Beat narration =
                new AnimeMomentHookEditorialScriptSubmission.Beat(
                        2,
                        "NARRATION",
                        null,
                        "setup",
                        "payoff",
                        "This bridge should be rejected when the candidate did not declare the gap compressible.",
                        "Connect the setup and payoff."
                );

        AnimeMomentHookEditorialScriptSubmission invalid =
                new AnimeMomentHookEditorialScriptSubmission(
                        valid.sourceFingerprint(),
                        valid.contextFingerprint(),
                        "candidate-no-gap",
                        valid.title(),
                        valid.openingStrategy(),
                        valid.spoilerPolicy(),
                        valid.targetShortSeconds(),
                        List.of(
                                valid.beats().get(0),
                                valid.beats().get(1),
                                narration,
                                valid.beats().get(3),
                                valid.beats().get(4)
                        ),
                        valid.closingStrategy()
                );

        assertThatThrownBy(() -> fixture.service.submit(86L, invalid))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("GPT-declared compressible section");
    }

    @Test
    void acceptsMultipleOrderedNarrationBeatsWithinOneDeclaredCompressibleGap() {
        Fixture fixture = fixture(Optional.empty());
        AnimeMomentHookEditorialScriptSubmission original = validScript();

        List<AnimeMomentHookEditorialScriptSubmission.Beat> beats = List.of(
                original.beats().get(0),
                original.beats().get(1),
                original.beats().get(2),
                new AnimeMomentHookEditorialScriptSubmission.Beat(
                        3,
                        "NARRATION",
                        null,
                        "setup",
                        "payoff",
                        "A second visual explanation uses different source footage.",
                        "Retain two separate editorial narration scenes inside this gap."
                ),
                new AnimeMomentHookEditorialScriptSubmission.Beat(
                        4,
                        "SOURCE_AUDIO",
                        "payoff",
                        null,
                        null,
                        null,
                        "Keep the authentic payoff after both narration beats."
                ),
                new AnimeMomentHookEditorialScriptSubmission.Beat(
                        5,
                        "NARRATION",
                        null,
                        "payoff",
                        null,
                        "That single reversal changes what the entire confrontation means.",
                        "End with the interpretation."
                )
        );

        AnimeMomentHookEditorialScriptSubmission submission =
                new AnimeMomentHookEditorialScriptSubmission(
                        original.sourceFingerprint(),
                        original.contextFingerprint(),
                        original.candidateKey(),
                        original.title(),
                        original.openingStrategy(),
                        original.spoilerPolicy(),
                        original.targetShortSeconds(),
                        beats,
                        original.closingStrategy()
                );

        AnimeMomentHookEditorialScriptResponse result = fixture.service.submit(86L, submission);
        assertThat(result.script().beats()).hasSize(6);
        assertThat(result.script().beats().get(2).afterAnchorKey()).isEqualTo("setup");
        assertThat(result.script().beats().get(3).afterAnchorKey()).isEqualTo("setup");
        assertThat(result.script().beats().get(4).anchorKey()).isEqualTo("payoff");
    }

    private Fixture fixture(Optional<AnimeMomentHookEditorialScript> existing) {
        AnimeMomentHookEditorialScriptRepository scriptRepository =
                mock(AnimeMomentHookEditorialScriptRepository.class);
        AnimeMomentHookEditorialPackageService packageService =
                mock(AnimeMomentHookEditorialPackageService.class);

        AnimeEpisodeIntelligenceProperties properties =
                new AnimeEpisodeIntelligenceProperties(
                        "anime-episode-intelligence-v1",
                        "agentic",
                        AnimeEpisodeIntelligenceProvider.EXTERNAL,
                        "gpt-5.6-sol"
                );

        AnimeMomentHookEditorialScriptService service =
                new AnimeMomentHookEditorialScriptService(
                        scriptRepository,
                        packageService,
                        properties,
                        new ObjectMapper()
                );

        when(packageService.getCurrent(86L)).thenReturn(editorialPackage());

        when(scriptRepository
                .findBySourceContentIdAndSourceFingerprintAndContextFingerprintAndCandidateKeyAndScriptVersionAndModel(
                        86L,
                        "source-fingerprint",
                        "context-fingerprint",
                        "candidate-1",
                        AnimeMomentHookEditorialScriptService.SCRIPT_VERSION,
                        "gpt-5.6-sol"
                ))
                .thenReturn(existing);

        when(scriptRepository.saveAndFlush(any()))
                .thenAnswer(invocation -> invocation.getArgument(0));

        return new Fixture(service, scriptRepository);
    }

    private AnimeMomentHookEditorialPackageResponse editorialPackage() {
        return new AnimeMomentHookEditorialPackageResponse(
                86L,
                "source-fingerprint",
                "context-fingerprint",
                AnimeMomentHookEditorialPackageService.PACKAGE_VERSION,
                "gpt-5.6-sol",
                2,
                List.of(candidate(true), candidate(false)),
                Instant.parse("2026-09-30T00:00:00Z"),
                Instant.parse("2026-09-30T00:00:00Z")
        );
    }

    private AnimeMomentHookEditorialPackageSubmission.Candidate candidate(
            boolean compressible
    ) {
        String candidateKey = compressible ? "candidate-1" : "candidate-no-gap";

        AnimeMomentHookEditorialPackageSubmission.Anchor setup =
                new AnimeMomentHookEditorialPackageSubmission.Anchor(
                        "setup",
                        "SETUP",
                        100.0,
                        112.0,
                        "Preserve the setup.",
                        "REQUIRED",
                        true,
                        true
                );

        AnimeMomentHookEditorialPackageSubmission.Anchor payoff =
                new AnimeMomentHookEditorialPackageSubmission.Anchor(
                        "payoff",
                        "PAYOFF",
                        145.0,
                        160.0,
                        "Preserve the payoff.",
                        "REQUIRED",
                        true,
                        true
                );

        return new AnimeMomentHookEditorialPackageSubmission.Candidate(
                candidateKey,
                "The reveal changes the fight",
                "He thinks the fight is already over.",
                95.0,
                170.0,
                "A setup and payoff form one coherent mini-story.",
                "POWER_REVEAL",
                "The payoff changes the audience's understanding.",
                120,
                List.of(setup, payoff),
                compressible
                        ? List.of(new AnimeMomentHookEditorialPackageSubmission.CompressibleSection(
                        "setup",
                        "payoff",
                        "Compress the connective explanation."
                ))
                        : List.of(),
                List.of("setup", "payoff")
        );
    }

    private AnimeMomentHookEditorialScriptSubmission validScript() {
        return new AnimeMomentHookEditorialScriptSubmission(
                "source-fingerprint",
                "context-fingerprint",
                "candidate-1",
                "The reveal changes the fight",
                "Open with one concise narration line that creates anticipation without spoiling the setup.",
                "Do not reveal the payoff before the viewer experiences the protected source moment.",
                110,
                List.of(
                        new AnimeMomentHookEditorialScriptSubmission.Beat(
                                0,
                                "NARRATION",
                                null,
                                null,
                                "setup",
                                "He thinks he already understands what is about to happen.",
                                "Create anticipation before the first protected source beat."
                        ),
                        new AnimeMomentHookEditorialScriptSubmission.Beat(
                                1,
                                "SOURCE_AUDIO",
                                "setup",
                                null,
                                null,
                                null,
                                "Let the anime establish the conflict in its own words."
                        ),
                        new AnimeMomentHookEditorialScriptSubmission.Beat(
                                2,
                                "NARRATION",
                                null,
                                "setup",
                                "payoff",
                                "What matters is the detail he has not accounted for yet.",
                                "Compress the connective chronology without explaining the payoff."
                        ),
                        new AnimeMomentHookEditorialScriptSubmission.Beat(
                                3,
                                "SOURCE_AUDIO",
                                "payoff",
                                null,
                                null,
                                null,
                                "Let the payoff and reaction play naturally."
                        ),
                        new AnimeMomentHookEditorialScriptSubmission.Beat(
                                4,
                                "NARRATION",
                                null,
                                "payoff",
                                null,
                                "That single reversal changes what the entire confrontation means.",
                                "Close with interpretation rather than repeating what the source said."
                        )
                ),
                "End immediately after the interpretive close; do not add a generic engagement question."
        );
    }

    private record Fixture(
            AnimeMomentHookEditorialScriptService service,
            AnimeMomentHookEditorialScriptRepository scriptRepository
    ) {
    }
}
