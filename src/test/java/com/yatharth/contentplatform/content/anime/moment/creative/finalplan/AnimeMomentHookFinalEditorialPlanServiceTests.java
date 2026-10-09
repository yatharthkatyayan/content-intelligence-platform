package com.yatharth.contentplatform.content.anime.moment.creative.finalplan;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageResponse;
import com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageService;
import com.yatharth.contentplatform.content.anime.moment.editorial.AnimeMomentHookEditorialPackageSubmission;
import com.yatharth.contentplatform.content.anime.moment.script.editorial.AnimeMomentHookEditorialScriptResponse;
import com.yatharth.contentplatform.content.anime.moment.script.editorial.AnimeMomentHookEditorialScriptService;
import com.yatharth.contentplatform.content.anime.moment.script.editorial.AnimeMomentHookEditorialScriptSubmission;
import com.yatharth.contentplatform.source.anime.editorial.AnimeEpisodeEditorialContextResponse;
import com.yatharth.contentplatform.source.anime.editorial.AnimeEpisodeEditorialContextService;
import com.yatharth.contentplatform.source.anime.intelligence.AnimeEpisodeIntelligenceProperties;
import com.yatharth.contentplatform.source.anime.intelligence.AnimeEpisodeIntelligenceProvider;
import org.junit.jupiter.api.Test;

import java.time.Instant;
import java.util.List;
import java.util.Optional;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

class AnimeMomentHookFinalEditorialPlanServiceTests {

    @Test
    void acceptsRevisedStoryRangeBeyondOriginalCandidateAndPersistsDependencyFingerprints() {
        Fixture fixture = fixture();

        when(fixture.repository.findBySourceContentIdAndSourceFingerprintAndContextFingerprintAndCandidateKeyAndFinalPlanVersionAndModel(
                86L,
                "source-fingerprint",
                "context-fingerprint",
                "candidate-1",
                AnimeMomentHookFinalEditorialPlanService.FINAL_PLAN_VERSION,
                "gpt-5.6-sol"
        )).thenReturn(Optional.empty());
        when(fixture.repository.saveAndFlush(any(AnimeMomentHookFinalEditorialPlan.class)))
                .thenAnswer(invocation -> invocation.getArgument(0));

        AnimeMomentHookFinalEditorialPlanSubmission submission = submission();

        AnimeMomentHookFinalEditorialPlanResponse response =
                fixture.service.submit(86L, submission);

        assertThat(response.storyStartSeconds()).isEqualTo(90.0);
        assertThat(response.storyEndSeconds()).isEqualTo(160.0);
        assertThat(response.candidateFingerprint()).hasSize(64);
        assertThat(response.scriptFingerprint()).hasSize(64);
        assertThat(response.plan().revisionReason())
                .contains("missing setup");
    }

    @Test
    void acceptsIntentionalFlashbackSourceOrdering() {
        Fixture fixture = fixture();

        when(fixture.repository.findBySourceContentIdAndSourceFingerprintAndContextFingerprintAndCandidateKeyAndFinalPlanVersionAndModel(
                86L,
                "source-fingerprint",
                "context-fingerprint",
                "candidate-1",
                AnimeMomentHookFinalEditorialPlanService.FINAL_PLAN_VERSION,
                "gpt-5.6-sol"
        )).thenReturn(Optional.empty());
        when(fixture.repository.saveAndFlush(any(AnimeMomentHookFinalEditorialPlan.class)))
                .thenAnswer(invocation -> invocation.getArgument(0));

        AnimeMomentHookFinalEditorialPlanSubmission flashback =
                new AnimeMomentHookFinalEditorialPlanSubmission(
                        "source-fingerprint",
                        "context-fingerprint",
                        "candidate-1",
                        60,
                        90.0,
                        160.0,
                        "story",
                        "Intentional non-linear editorial order",
                        List.of(
                                scene(0, "SOURCE_AUDIO", 120.0, 125.0, null, null, null),
                                scene(1, "NARRATION_OVER_SOURCE", 110.0, 115.0, null, 5, "Flashback")
                        )
                );

        AnimeMomentHookFinalEditorialPlanResponse response =
                fixture.service.submit(86L, flashback);

        assertThat(response.plan().scenes()).hasSize(2);
        assertThat(response.plan().scenes().get(1).sourceStartTimeSeconds())
                .isEqualTo(110.0);
    }

    @Test
    void acceptsScopedOriginalAudioVisualReactionAndRejectsOutOfBounds() {
        Fixture fixture = fixture();
        AnimeMomentHookFinalEditorialPlanSubmission.SourceReactionInsert valid =
                new AnimeMomentHookFinalEditorialPlanSubmission.SourceReactionInsert(
                        100.0, 103.0, 110.0, "PORTRAIT_CENTER");

        var original = submission();
        var sourceScene = original.scenes().get(0);
        var withReaction = new AnimeMomentHookFinalEditorialPlanSubmission.Scene(
                sourceScene.order(), sourceScene.type(),
                sourceScene.sourceStartTimeSeconds(), sourceScene.sourceEndTimeSeconds(),
                sourceScene.sourceFrameTimeSeconds(), sourceScene.durationSeconds(),
                sourceScene.narrationText(), sourceScene.captionStyle(),
                sourceScene.framing(), sourceScene.storyPurpose(),
                sourceScene.intentionalPartialStart(), sourceScene.intentionalPartialEnd(),
                sourceScene.sourceDialogueWords(), valid);
        var validPlan = new AnimeMomentHookFinalEditorialPlanSubmission(
                original.sourceFingerprint(), original.contextFingerprint(),
                original.candidateKey(), original.targetShortSeconds(),
                original.storyStartSeconds(), original.storyEndSeconds(),
                original.editorialSummary(), original.revisionReason(),
                List.of(withReaction, original.scenes().get(1), original.scenes().get(2)));

        when(fixture.repository.findBySourceContentIdAndSourceFingerprintAndContextFingerprintAndCandidateKeyAndFinalPlanVersionAndModel(
                86L, "source-fingerprint", "context-fingerprint",
                "candidate-1", AnimeMomentHookFinalEditorialPlanService.FINAL_PLAN_VERSION,
                "gpt-5.6-sol")).thenReturn(Optional.empty());
        when(fixture.repository.saveAndFlush(any(AnimeMomentHookFinalEditorialPlan.class)))
                .thenAnswer(invocation -> invocation.getArgument(0));

        assertThat(fixture.service.submit(86L, validPlan).plan()
                .scenes().get(0).videoReactionInsert())
                .isEqualTo(valid);

        var invalid = new AnimeMomentHookFinalEditorialPlanSubmission.Scene(
                0, "SOURCE_AUDIO", 95.0, 105.0, null, null, null,
                "NORMAL", "FIT_BLUR", "source",
                false, false, List.of(),
                new AnimeMomentHookFinalEditorialPlanSubmission.SourceReactionInsert(
                        102.0, 106.0, 110.0, "PORTRAIT_CENTER"));
        var invalidPlan = new AnimeMomentHookFinalEditorialPlanSubmission(
                original.sourceFingerprint(), original.contextFingerprint(),
                original.candidateKey(), original.targetShortSeconds(),
                original.storyStartSeconds(), original.storyEndSeconds(),
                original.editorialSummary(), original.revisionReason(),
                List.of(invalid, original.scenes().get(1), original.scenes().get(2)));
        org.assertj.core.api.Assertions.assertThatThrownBy(
                () -> fixture.service.submit(86L, invalidPlan))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("inside its exact source clip");
    }

    @Test
    void rejectsSourceReactionOnNarrationScene() {
        Fixture fixture = fixture();
        var original = submission();
        var old = original.scenes().get(1);
        var bad = new AnimeMomentHookFinalEditorialPlanSubmission.Scene(
                old.order(), old.type(), old.sourceStartTimeSeconds(),
                old.sourceEndTimeSeconds(), old.sourceFrameTimeSeconds(),
                old.durationSeconds(), old.narrationText(), old.captionStyle(),
                old.framing(), old.storyPurpose(), false, false, List.of(),
                new AnimeMomentHookFinalEditorialPlanSubmission.SourceReactionInsert(
                        105.0, 107.0, 108.0, "FIT_BLUR"));
        var invalid = new AnimeMomentHookFinalEditorialPlanSubmission(
                original.sourceFingerprint(), original.contextFingerprint(),
                original.candidateKey(), original.targetShortSeconds(),
                original.storyStartSeconds(), original.storyEndSeconds(),
                original.editorialSummary(), original.revisionReason(),
                List.of(original.scenes().get(0), bad, original.scenes().get(2)));
        org.assertj.core.api.Assertions.assertThatThrownBy(
                () -> fixture.service.submit(86L, invalid))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("requires SOURCE_AUDIO");
    }

    @Test
    void validatesApprovedFullCoverageMixedWideAndPortraitFrames() {
        Fixture fixture = fixture();
        var original = submission();
        var source = original.scenes().get(0);
        var approved = List.of(
                new AnimeMomentHookFinalEditorialPlanSubmission.ManualShotEdit(
                        95.0, 98.0, "FIT_BLUR", null, "STATIC"),
                new AnimeMomentHookFinalEditorialPlanSubmission.ManualShotEdit(
                        98.0, 105.0, "PORTRAIT_RIGHT", 0.72, "STATIC"));
        var scene = new AnimeMomentHookFinalEditorialPlanSubmission.Scene(
                0, source.type(), 95.0, 105.0, null, null, null,
                "NORMAL", "FIT_BLUR", "approved two-shot",
                false, false, List.of(), null, approved);
        var accepted = new AnimeMomentHookFinalEditorialPlanSubmission(
                original.sourceFingerprint(), original.contextFingerprint(),
                original.candidateKey(), original.targetShortSeconds(),
                original.storyStartSeconds(), original.storyEndSeconds(),
                original.editorialSummary(), original.revisionReason(),
                List.of(scene, original.scenes().get(1), original.scenes().get(2)));
        when(fixture.repository.findBySourceContentIdAndSourceFingerprintAndContextFingerprintAndCandidateKeyAndFinalPlanVersionAndModel(
                86L, "source-fingerprint", "context-fingerprint", "candidate-1",
                AnimeMomentHookFinalEditorialPlanService.FINAL_PLAN_VERSION,
                "gpt-5.6-sol")).thenReturn(Optional.empty());
        when(fixture.repository.saveAndFlush(any(AnimeMomentHookFinalEditorialPlan.class)))
                .thenAnswer(invocation -> invocation.getArgument(0));
        assertThat(fixture.service.submit(86L, accepted).plan()
                .scenes().get(0).videoShotEdits()).containsExactlyElementsOf(approved);

        var incomplete = new AnimeMomentHookFinalEditorialPlanSubmission.Scene(
                0, "SOURCE_AUDIO", 95.0, 105.0, null, null, null,
                "NORMAL", "FIT_BLUR", "incomplete", false, false, List.of(),
                null, approved.subList(0, 1));
        var invalid = new AnimeMomentHookFinalEditorialPlanSubmission(
                original.sourceFingerprint(), original.contextFingerprint(),
                original.candidateKey(), original.targetShortSeconds(),
                original.storyStartSeconds(), original.storyEndSeconds(),
                original.editorialSummary(), original.revisionReason(),
                List.of(incomplete, original.scenes().get(1), original.scenes().get(2)));
        org.assertj.core.api.Assertions.assertThatThrownBy(
                () -> fixture.service.submit(86L, invalid))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("entire moving scene");
    }

    private Fixture fixture() {
        AnimeMomentHookFinalEditorialPlanRepository repository =
                mock(AnimeMomentHookFinalEditorialPlanRepository.class);
        AnimeEpisodeEditorialContextService contextService =
                mock(AnimeEpisodeEditorialContextService.class);
        AnimeMomentHookEditorialPackageService packageService =
                mock(AnimeMomentHookEditorialPackageService.class);
        AnimeMomentHookEditorialScriptService scriptService =
                mock(AnimeMomentHookEditorialScriptService.class);

        AnimeEpisodeIntelligenceProperties properties =
                new AnimeEpisodeIntelligenceProperties(
                        "v1",
                        "external",
                        AnimeEpisodeIntelligenceProvider.EXTERNAL,
                        "gpt-5.6-sol"
                );

        when(contextService.get(86L)).thenReturn(context());
        when(packageService.getCurrent(86L)).thenReturn(editorialPackage());
        when(scriptService.getCurrent(86L, "candidate-1")).thenReturn(script());

        AnimeMomentHookFinalEditorialPlanService service =
                new AnimeMomentHookFinalEditorialPlanService(
                        repository,
                        contextService,
                        packageService,
                        scriptService,
                        properties,
                        new ObjectMapper()
                );

        return new Fixture(repository, service);
    }

    private AnimeEpisodeEditorialContextResponse context() {
        return new AnimeEpisodeEditorialContextResponse(
                "anime-editorial-context-v1",
                "context-fingerprint",
                86L,
                "episode",
                "description",
                "local-media:///episode.mkv",
                "source-fingerprint",
                "transcript-config",
                1435.0,
                new AnimeEpisodeEditorialContextResponse.Transcript(
                        "en",
                        "WHISPER_X",
                        "distil-large-v3",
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

    private AnimeMomentHookEditorialPackageResponse editorialPackage() {
        AnimeMomentHookEditorialPackageSubmission.Candidate candidate =
                new AnimeMomentHookEditorialPackageSubmission.Candidate(
                        "candidate-1",
                        "title",
                        "hook",
                        100.0,
                        140.0,
                        "base story",
                        "HYPE",
                        "why",
                        60,
                        List.of(new AnimeMomentHookEditorialPackageSubmission.Anchor(
                                "anchor-1",
                                "SETUP",
                                100.0,
                                110.0,
                                "setup",
                                "REQUIRED",
                                true,
                                true
                        )),
                        List.of(),
                        List.of("anchor-1")
                );

        return new AnimeMomentHookEditorialPackageResponse(
                86L,
                "source-fingerprint",
                "context-fingerprint",
                "anime-moment-hook-editorial-v1",
                "gpt-5.6-sol",
                1,
                List.of(candidate),
                Instant.now(),
                Instant.now()
        );
    }

    private AnimeMomentHookEditorialScriptResponse script() {
        AnimeMomentHookEditorialScriptSubmission submission =
                new AnimeMomentHookEditorialScriptSubmission(
                        "source-fingerprint",
                        "context-fingerprint",
                        "candidate-1",
                        "title",
                        "source-led",
                        "episode-only",
                        60,
                        List.of(new AnimeMomentHookEditorialScriptSubmission.Beat(
                                0,
                                "SOURCE_AUDIO",
                                "anchor-1",
                                null,
                                null,
                                null,
                                "setup"
                        )),
                        "source-led"
                );

        return new AnimeMomentHookEditorialScriptResponse(
                86L,
                "source-fingerprint",
                "context-fingerprint",
                "candidate-1",
                "anime-moment-hook-editorial-v1",
                "anime-moment-hook-editorial-script-v1",
                "gpt-5.6-sol",
                60,
                submission,
                Instant.now(),
                Instant.now()
        );
    }

    private AnimeMomentHookFinalEditorialPlanSubmission submission() {
        return new AnimeMomentHookFinalEditorialPlanSubmission(
                "source-fingerprint",
                "context-fingerprint",
                "candidate-1",
                70,
                90.0,
                160.0,
                "Expanded self-contained story",
                "The earlier candidate was missing setup and causal context.",
                List.of(
                        scene(0, "SOURCE_AUDIO", 95.0, 105.0, null, null, null),
                        scene(1, "NARRATION_OVER_SOURCE", 105.0, 110.0, null, 5, "Bridge the threat."),
                        scene(2, "SOURCE_AUDIO", 120.0, 130.0, null, null, null)
                )
        );
    }

    private AnimeMomentHookFinalEditorialPlanSubmission.Scene scene(
            int order,
            String type,
            Double start,
            Double end,
            Double frame,
            Integer duration,
            String narration
    ) {
        return new AnimeMomentHookFinalEditorialPlanSubmission.Scene(
                order,
                type,
                start,
                end,
                frame,
                duration,
                narration,
                "NORMAL",
                "FIT_BLUR",
                "purpose-" + order
        );
    }

    private record Fixture(
            AnimeMomentHookFinalEditorialPlanRepository repository,
            AnimeMomentHookFinalEditorialPlanService service
    ) {
    }
}
