package com.yatharth.contentplatform.source.anime.transcript.verification;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.source.anime.intelligence.AnimeEpisodeIntelligenceProperties;
import com.yatharth.contentplatform.source.anime.intelligence.AnimeEpisodeIntelligenceProvider;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentCaptor;

import java.util.List;
import java.util.Optional;
import java.util.concurrent.atomic.AtomicReference;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

class AnimeDubTranscriptVerificationServiceTests {

    @Test
    void persistsReadyArtifactOnlyAfterEveryWhisperWordIsCovered() {
        Fixture fixture = fixture();

        AnimeDubTranscriptVerificationSubmission submission =
                new AnimeDubTranscriptVerificationSubmission(
                        "source-fingerprint",
                        "whisper-config",
                        "raw-fingerprint",
                        "anime-analysis-source.mp4",
                        "large-v3",
                        2,
                        List.of(0, 1, 2, 3),
                        List.of(
                                new AnimeDubTranscriptVerificationSubmission.Span(
                                        0,
                                        1,
                                        List.of("the", "star"),
                                        List.of("the", "star"),
                                        AnimeDubTranscriptVerificationSpanStatus.VERIFIED_UNCHANGED,
                                        0.99,
                                        null
                                ),
                                new AnimeDubTranscriptVerificationSubmission.Span(
                                        2,
                                        3,
                                        List.of("plasma", "fessel"),
                                        List.of("plasma", "vessel"),
                                        AnimeDubTranscriptVerificationSpanStatus.VERIFIED_CORRECTED,
                                        0.99,
                                        "Jujutsu Kaisen terminology confirms Star Plasma Vessel."
                                )
                        )
                );

        AnimeDubTranscriptVerificationResponse response =
                fixture.service().submit(86L, submission);

        assertThat(response.status())
                .isEqualTo(AnimeDubTranscriptVerificationStatus.READY);
        assertThat(response.readyForProduction()).isTrue();
        assertThat(response.wordCount()).isEqualTo(4);
        assertThat(response.spanCount()).isEqualTo(2);
        assertThat(response.correctedSpanCount()).isEqualTo(1);
        assertThat(response.ambiguousSpanCount()).isZero();
        assertThat(response.verifiedText()).isEqualTo("the star plasma vessel");
        assertThat(response.verifiedTranscriptFingerprint()).hasSize(64);
        assertThat(response.spans().get(1).startTimeSeconds()).isEqualTo(10.51);
        assertThat(response.spans().get(1).endTimeSeconds()).isEqualTo(11.4);

        ArgumentCaptor<AnimeDubTranscriptVerificationArtifact> captor =
                ArgumentCaptor.forClass(AnimeDubTranscriptVerificationArtifact.class);
        verify(fixture.repository()).saveAndFlush(captor.capture());

        AnimeDubTranscriptVerificationArtifact persisted = captor.getValue();
        assertThat(persisted.getStatus()).isEqualTo("READY");
        assertThat(persisted.getRawTranscriptFingerprint()).isEqualTo("raw-fingerprint");
        assertThat(persisted.getVerifiedTranscriptFingerprint()).hasSize(64);
        assertThat(persisted.getVerificationVersion())
                .isEqualTo(AnimeDubTranscriptVerificationService.VERIFICATION_VERSION);

        assertThat(fixture.service().findReady(86L))
                .isPresent()
                .get()
                .extracting(AnimeDubTranscriptVerificationResponse::verifiedText)
                .isEqualTo("the star plasma vessel");
    }

    @Test
    void rejectsAnyCoverageGapBeforePersistence() {
        Fixture fixture = fixture();

        AnimeDubTranscriptVerificationSubmission submission =
                new AnimeDubTranscriptVerificationSubmission(
                        "source-fingerprint",
                        "whisper-config",
                        "raw-fingerprint",
                        "anime-analysis-source.mp4",
                        "large-v3",
                        2,
                        List.of(0, 1, 2, 3),
                        List.of(
                                unchanged(0, 0, List.of("the")),
                                unchanged(2, 3, List.of("plasma", "fessel"))
                        )
                );

        assertThatThrownBy(() -> fixture.service().submit(86L, submission))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("no gaps or overlaps")
                .hasMessageContaining("expectedStartWordIndex=1");
    }

    @Test
    void rejectsIncompleteOrSinglePassAudioReviewAttestation() {
        Fixture fixture = fixture();

        AnimeDubTranscriptVerificationSubmission incomplete =
                new AnimeDubTranscriptVerificationSubmission(
                        "source-fingerprint",
                        "whisper-config",
                        "raw-fingerprint",
                        "anime-analysis-source.mp4",
                        "large-v3",
                        2,
                        List.of(0, 1, 2),
                        List.of(
                                unchanged(
                                        0,
                                        3,
                                        List.of(
                                                "the",
                                                "star",
                                                "plasma",
                                                "fessel"
                                        )
                                )
                        )
                );

        assertThatThrownBy(() -> fixture.service().submit(86L, incomplete))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("every WhisperX word");

        AnimeDubTranscriptVerificationSubmission singlePass =
                new AnimeDubTranscriptVerificationSubmission(
                        "source-fingerprint",
                        "whisper-config",
                        "raw-fingerprint",
                        "anime-analysis-source.mp4",
                        "large-v3",
                        1,
                        List.of(0, 1, 2, 3),
                        List.of(
                                unchanged(
                                        0,
                                        3,
                                        List.of(
                                                "the",
                                                "star",
                                                "plasma",
                                                "fessel"
                                        )
                                )
                        )
                );

        assertThatThrownBy(() -> fixture.service().submit(86L, singlePass))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("at least two complete audio review passes");
    }

    @Test
    void rejectsLowConfidenceVerifiedSpanAndRequiresAmbiguousInstead() {
        Fixture fixture = fixture();

        AnimeDubTranscriptVerificationSubmission submission =
                new AnimeDubTranscriptVerificationSubmission(
                        "source-fingerprint",
                        "whisper-config",
                        "raw-fingerprint",
                        "anime-analysis-source.mp4",
                        "large-v3",
                        2,
                        List.of(0, 1, 2, 3),
                        List.of(
                                new AnimeDubTranscriptVerificationSubmission.Span(
                                        0,
                                        3,
                                        List.of("the", "star", "plasma", "fessel"),
                                        List.of("the", "star", "plasma", "vessel"),
                                        AnimeDubTranscriptVerificationSpanStatus.VERIFIED_CORRECTED,
                                        0.72,
                                        "Still uncertain."
                                )
                        )
                );

        assertThatThrownBy(() -> fixture.service().submit(86L, submission))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("confidence >= 0.9")
                .hasMessageContaining("Use AMBIGUOUS");
    }

    @Test
    void persistsCompleteAmbiguousArtifactButMarksItNotProductionReady() {
        Fixture fixture = fixture();

        AnimeDubTranscriptVerificationSubmission submission =
                new AnimeDubTranscriptVerificationSubmission(
                        "source-fingerprint",
                        "whisper-config",
                        "raw-fingerprint",
                        "anime-analysis-source.mp4",
                        "large-v3",
                        2,
                        List.of(0, 1, 2, 3),
                        List.of(
                                unchanged(0, 2, List.of("the", "star", "plasma")),
                                new AnimeDubTranscriptVerificationSubmission.Span(
                                        3,
                                        3,
                                        List.of("fessel"),
                                        List.of(),
                                        AnimeDubTranscriptVerificationSpanStatus.AMBIGUOUS,
                                        0.55,
                                        "Audio needs another verification pass."
                                )
                        )
                );

        AnimeDubTranscriptVerificationResponse response =
                fixture.service().submit(86L, submission);

        assertThat(response.status())
                .isEqualTo(AnimeDubTranscriptVerificationStatus.NEEDS_REVIEW);
        assertThat(response.readyForProduction()).isFalse();
        assertThat(response.ambiguousSpanCount()).isEqualTo(1);
        assertThat(response.verifiedText()).isNull();
        assertThat(response.verifiedTranscriptFingerprint()).isNull();

        assertThatThrownBy(() -> fixture.service().getReady(86L))
                .isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("still needs review");
        assertThat(fixture.service().findReady(86L)).isEmpty();
    }

    private AnimeDubTranscriptVerificationSubmission.Span unchanged(
            int startWordIndex,
            int endWordIndex,
            List<String> words
    ) {
        return new AnimeDubTranscriptVerificationSubmission.Span(
                startWordIndex,
                endWordIndex,
                words,
                words,
                AnimeDubTranscriptVerificationSpanStatus.VERIFIED_UNCHANGED,
                0.99,
                null
        );
    }

    private Fixture fixture() {
        AnimeDubTranscriptVerificationArtifactRepository repository =
                mock(AnimeDubTranscriptVerificationArtifactRepository.class);
        AnimeDubTranscriptVerificationContextService contextService =
                mock(AnimeDubTranscriptVerificationContextService.class);

        AnimeEpisodeIntelligenceProperties properties =
                new AnimeEpisodeIntelligenceProperties(
                        "anime-episode-intelligence-v1",
                        "agentic",
                        AnimeEpisodeIntelligenceProvider.EXTERNAL,
                        "gpt-5.6-sol"
                );

        AnimeDubTranscriptVerificationService service =
                new AnimeDubTranscriptVerificationService(
                        repository,
                        contextService,
                        properties,
                        new ObjectMapper()
                );

        AtomicReference<AnimeDubTranscriptVerificationArtifact> stored =
                new AtomicReference<>();

        when(contextService.get(86L)).thenReturn(context());
        when(repository
                .findBySourceContentIdAndSourceFingerprintAndConfigFingerprintAndRawTranscriptFingerprintAndVerificationVersionAndModel(
                        86L,
                        "source-fingerprint",
                        "whisper-config",
                        "raw-fingerprint",
                        AnimeDubTranscriptVerificationService.VERIFICATION_VERSION,
                        "gpt-5.6-sol"
                ))
                .thenAnswer(invocation -> Optional.ofNullable(stored.get()));
        when(repository.saveAndFlush(any()))
                .thenAnswer(invocation -> {
                    AnimeDubTranscriptVerificationArtifact entity = invocation.getArgument(0);
                    stored.set(entity);
                    return entity;
                });

        return new Fixture(service, repository);
    }

    private AnimeDubTranscriptVerificationContext context() {
        List<AnimeDubTranscriptVerificationContext.Word> words = List.of(
                new AnimeDubTranscriptVerificationContext.Word(
                        0, "the", "the", 10.0, 10.2, 0.99,
                        false, null, null, null
                ),
                new AnimeDubTranscriptVerificationContext.Word(
                        1, "star", "star", 10.21, 10.5, 0.98,
                        false, null, null, null
                ),
                new AnimeDubTranscriptVerificationContext.Word(
                        2, "plasma", "plasma", 10.51, 10.9, 0.96,
                        false, null, null, null
                ),
                new AnimeDubTranscriptVerificationContext.Word(
                        3, "fessel", "vessel", 10.91, 11.4, 0.61,
                        true, 0.99, "existing sparse correction", "gpt-5.6-sol"
                )
        );

        return new AnimeDubTranscriptVerificationContext(
                AnimeDubTranscriptVerificationContextService.VERIFICATION_CONTEXT_VERSION,
                "raw-fingerprint",
                "effective-fingerprint",
                86L,
                "Jujutsu Kaisen S02E01",
                "source-fingerprint",
                "whisper-config",
                "anime-analysis-source.mp4",
                "proxy-config",
                1435.086,
                1435.086,
                0.0,
                1435.086,
                1,
                "en",
                "whisperx",
                "distil-large-v3",
                words.size(),
                1,
                "the star plasma fessel",
                "the star plasma vessel",
                words
        );
    }

    private record Fixture(
            AnimeDubTranscriptVerificationService service,
            AnimeDubTranscriptVerificationArtifactRepository repository
    ) {
    }
}
