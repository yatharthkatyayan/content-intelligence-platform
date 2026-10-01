package com.yatharth.contentplatform.content.anime.moment.editorial;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.source.anime.editorial.AnimeEpisodeEditorialContextResponse;
import com.yatharth.contentplatform.source.anime.editorial.AnimeEpisodeEditorialContextService;
import com.yatharth.contentplatform.source.anime.intelligence.AnimeEpisodeIntelligence;
import com.yatharth.contentplatform.source.anime.intelligence.AnimeEpisodeIntelligenceProperties;
import com.yatharth.contentplatform.source.anime.intelligence.AnimeEpisodeIntelligenceProvider;
import com.yatharth.contentplatform.source.anime.intelligence.AnimeEpisodeIntelligenceRepository;
import org.junit.jupiter.api.Test;

import java.util.List;
import java.util.Optional;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

class AnimeMomentHookEditorialPackageServiceTests {

    @Test
    void acceptsCurrentEditorialPackageAndPersistsAllCandidates() {
        Fixture fixture = fixture();

        AnimeMomentHookEditorialPackageSubmission submission = validSubmission();

        AnimeMomentHookEditorialPackageResponse response = fixture.service.submit(
                86L,
                submission
        );

        assertThat(response.sourceContentId()).isEqualTo(86L);
        assertThat(response.sourceFingerprint()).isEqualTo("source-fingerprint");
        assertThat(response.contextFingerprint()).isEqualTo("context-fingerprint");
        assertThat(response.packageVersion())
                .isEqualTo(AnimeMomentHookEditorialPackageService.PACKAGE_VERSION);
        assertThat(response.model()).isEqualTo("gpt-5.6-sol");
        assertThat(response.candidateCount()).isEqualTo(1);
        assertThat(response.candidates().getFirst().candidateKey())
                .isEqualTo("candidate-1");

        verify(fixture.packageRepository).saveAndFlush(any());
    }

    @Test
    void rejectsPackageGeneratedFromStaleEditorialContext() {
        Fixture fixture = fixture();

        AnimeMomentHookEditorialPackageSubmission stale =
                new AnimeMomentHookEditorialPackageSubmission(
                        "source-fingerprint",
                        "old-context-fingerprint",
                        validSubmission().candidates()
                );

        assertThatThrownBy(() -> fixture.service.submit(86L, stale))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("contextFingerprint");
    }

    @Test
    void requiresMustExperienceAnchorsToBeProtected() {
        Fixture fixture = fixture();

        AnimeMomentHookEditorialPackageSubmission.Candidate candidate =
                validSubmission().candidates().getFirst();

        AnimeMomentHookEditorialPackageSubmission invalid =
                new AnimeMomentHookEditorialPackageSubmission(
                        "source-fingerprint",
                        "context-fingerprint",
                        List.of(new AnimeMomentHookEditorialPackageSubmission.Candidate(
                                candidate.candidateKey(),
                                candidate.title(),
                                candidate.hook(),
                                candidate.storyStartSeconds(),
                                candidate.storyEndSeconds(),
                                candidate.storySummary(),
                                candidate.editorialAngle(),
                                candidate.whyThisWorks(),
                                candidate.targetShortSeconds(),
                                candidate.anchors(),
                                candidate.compressibleSections(),
                                List.of()
                        ))
                );

        assertThatThrownBy(() -> fixture.service.submit(86L, invalid))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("mustExperience anchor");
    }

    private Fixture fixture() {
        AnimeMomentHookEditorialPackageRepository packageRepository =
                mock(AnimeMomentHookEditorialPackageRepository.class);
        AnimeEpisodeEditorialContextService contextService =
                mock(AnimeEpisodeEditorialContextService.class);
        AnimeEpisodeIntelligenceRepository intelligenceRepository =
                mock(AnimeEpisodeIntelligenceRepository.class);

        AnimeEpisodeIntelligenceProperties properties =
                new AnimeEpisodeIntelligenceProperties(
                        "anime-episode-intelligence-v1",
                        "agentic",
                        AnimeEpisodeIntelligenceProvider.EXTERNAL,
                        "gpt-5.6-sol"
                );

        AnimeMomentHookEditorialPackageService service =
                new AnimeMomentHookEditorialPackageService(
                        packageRepository,
                        contextService,
                        intelligenceRepository,
                        properties,
                        new ObjectMapper()
                );

        when(contextService.get(86L)).thenReturn(editorialContext());
        when(intelligenceRepository
                .findTopBySourceContentIdAndSourceFingerprintOrderByCreatedAtDesc(
                        86L,
                        "source-fingerprint"
                ))
                .thenReturn(Optional.of(new AnimeEpisodeIntelligence()));

        when(packageRepository
                .findBySourceContentIdAndSourceFingerprintAndContextFingerprintAndPackageVersionAndModel(
                        86L,
                        "source-fingerprint",
                        "context-fingerprint",
                        AnimeMomentHookEditorialPackageService.PACKAGE_VERSION,
                        "gpt-5.6-sol"
                ))
                .thenReturn(Optional.empty());

        when(packageRepository.saveAndFlush(any()))
                .thenAnswer(invocation -> invocation.getArgument(0));

        return new Fixture(
                service,
                packageRepository
        );
    }

    private AnimeEpisodeEditorialContextResponse editorialContext() {
        return new AnimeEpisodeEditorialContextResponse(
                "anime-editorial-context-v1",
                "context-fingerprint",
                86L,
                "Episode 1",
                "Test episode",
                "local-media:///episode.mkv",
                "source-fingerprint",
                "whisper-config",
                1440.0,
                new AnimeEpisodeEditorialContextResponse.Transcript(
                        "en",
                        "whisperx",
                        "large-v3",
                        0,
                        "",
                        List.of()
                ),
                new AnimeEpisodeEditorialContextResponse.VideoAnalysis(
                        "anime-shot-v1",
                        60,
                        0,
                        List.of()
                )
        );
    }

    private AnimeMomentHookEditorialPackageSubmission validSubmission() {
        AnimeMomentHookEditorialPackageSubmission.Anchor setup =
                new AnimeMomentHookEditorialPackageSubmission.Anchor(
                        "setup",
                        "SETUP",
                        100.0,
                        112.0,
                        "Establish the threat and character objective.",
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
                        "Preserve the decisive payoff and immediate reaction.",
                        "REQUIRED",
                        true,
                        true
                );

        AnimeMomentHookEditorialPackageSubmission.Candidate candidate =
                new AnimeMomentHookEditorialPackageSubmission.Candidate(
                        "candidate-1",
                        "The reveal changes the fight",
                        "He thinks the fight is already over.",
                        95.0,
                        170.0,
                        "A setup, reversal and payoff that forms one coherent mini-story.",
                        "POWER_REVEAL",
                        "The reveal changes the audience's understanding and pays off visually.",
                        120,
                        List.of(setup, payoff),
                        List.of(new AnimeMomentHookEditorialPackageSubmission.CompressibleSection(
                                "setup",
                                "payoff",
                                "Compress the connective explanation without losing chronology."
                        )),
                        List.of("setup", "payoff")
                );

        return new AnimeMomentHookEditorialPackageSubmission(
                "source-fingerprint",
                "context-fingerprint",
                List.of(candidate)
        );
    }

    private record Fixture(
            AnimeMomentHookEditorialPackageService service,
            AnimeMomentHookEditorialPackageRepository packageRepository
    ) {
    }
}
