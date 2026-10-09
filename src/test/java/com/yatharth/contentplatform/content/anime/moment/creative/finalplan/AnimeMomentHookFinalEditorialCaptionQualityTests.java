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
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

class AnimeMomentHookFinalEditorialCaptionQualityTests {

    @Test
    void rejectsSourceAudioWhenAnyDisplayedWhisperWordIsUnverified() {
        Fixture fixture = fixture(context(List.of(
                word(10, "We", "We", 100.0, 100.2),
                word(11, "are", "are", 100.25, 100.45),
                word(12, "strongest.", "strongest.", 100.50, 100.90)
        )));

        AnimeMomentHookFinalEditorialPlanSubmission submission = plan(
                sourceScene(0, 99.9, 101.0, List.of()),
                narrationScene(1, 110.0, 113.0, "Then the attack comes.")
        );

        assertThatThrownBy(() -> fixture.service.submit(86L, submission))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("verify every WhisperX word");
    }

    @Test
    void acceptsGptVerifiedLexicalTextWhileKeepingExactWhisperTiming() {
        List<AnimeEpisodeEditorialContextResponse.Word> words = List.of(
                word(20, "They", "They", 100.0, 100.2),
                word(21, "strongest.", "strongest.", 100.25, 100.75)
        );
        Fixture fixture = fixture(context(words));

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

        AnimeMomentHookFinalEditorialPlanSubmission submission = plan(
                sourceScene(
                        0,
                        99.9,
                        100.9,
                        List.of(
                                verified(20, "They", "The", 100.0, 100.2, "Context resolves article"),
                                verified(21, "strongest.", "strongest.", 100.25, 100.75, "Clear source word")
                        )
                ),
                narrationScene(1, 110.0, 113.0, "Then the attack comes.")
        );

        AnimeMomentHookFinalEditorialPlanResponse response = fixture.service.submit(86L, submission);

        assertThat(response.plan().scenes().getFirst().sourceDialogueWords())
                .extracting(AnimeMomentHookFinalEditorialPlanSubmission.VerifiedSourceWord::verifiedText)
                .containsExactly("The", "strongest.");
    }

    @Test
    void rejectsSourceAudioThatEndsOnContinuationInsteadOfCompleteSentence() {
        List<AnimeEpisodeEditorialContextResponse.Word> words = List.of(
                word(30, "But", "But", 100.0, 100.2),
                word(31, "sure,", "sure,", 100.25, 100.55),
                word(32, "count", "count", 100.70, 100.90),
                word(33, "me", "me", 100.95, 101.08),
                word(34, "in.", "in.", 101.12, 101.35)
        );
        Fixture fixture = fixture(context(words));

        AnimeMomentHookFinalEditorialPlanSubmission submission = plan(
                sourceScene(
                        0,
                        99.9,
                        100.60,
                        List.of(
                                verified(30, "But", "But", 100.0, 100.2, "Clear"),
                                verified(31, "sure,", "sure,", 100.25, 100.55, "Clear")
                        )
                ),
                narrationScene(1, 110.0, 113.0, "Then the attack comes.")
        );

        assertThatThrownBy(() -> fixture.service.submit(86L, submission))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("complete verified utterance");
    }

    @Test
    void captionContextShowsFollowingWhisperWordsForBoundaryRepair() {
        List<AnimeEpisodeEditorialContextResponse.Word> words = List.of(
                word(30, "But", "But", 100.0, 100.2),
                word(31, "sure,", "sure,", 100.25, 100.55),
                word(32, "count", "count", 100.70, 100.90),
                word(33, "me", "me", 100.95, 101.08),
                word(34, "in.", "in.", 101.12, 101.35)
        );
        AnimeEpisodeEditorialContextResponse context = context(words);
        Fixture fixture = fixture(context);

        AnimeMomentHookFinalEditorialPlan legacyPlan = new AnimeMomentHookFinalEditorialPlan();
        legacyPlan.setSourceContentId(86L);
        legacyPlan.setSourceFingerprint("source-fingerprint");
        legacyPlan.setContextFingerprint("context-fingerprint");
        legacyPlan.setCandidateKey("candidate-1");
        legacyPlan.setEditorialPackageVersion("anime-moment-hook-editorial-v1");
        legacyPlan.setScriptVersion("anime-moment-hook-editorial-script-v1");
        legacyPlan.setFinalPlanVersion("anime-moment-hook-final-editorial-v1");
        legacyPlan.setModel("gpt-5.6-sol");
        legacyPlan.setCandidateFingerprint(fixture.candidateFingerprint);
        legacyPlan.setScriptFingerprint(fixture.scriptFingerprint);
        legacyPlan.setTargetShortSeconds(70);
        legacyPlan.setStoryStartSeconds(90.0);
        legacyPlan.setStoryEndSeconds(130.0);
        legacyPlan.setPlanJson("""
                {
                  "sourceFingerprint":"source-fingerprint",
                  "contextFingerprint":"context-fingerprint",
                  "candidateKey":"candidate-1",
                  "targetShortSeconds":70,
                  "storyStartSeconds":90.0,
                  "storyEndSeconds":130.0,
                  "editorialSummary":"story",
                  "revisionReason":"revision",
                  "scenes":[
                    {
                      "order":0,
                      "type":"SOURCE_AUDIO",
                      "sourceStartTimeSeconds":99.9,
                      "sourceEndTimeSeconds":100.60,
                      "captionStyle":"NORMAL",
                      "framing":"FIT_BLUR",
                      "storyPurpose":"cliffhanger"
                    },
                    {
                      "order":1,
                      "type":"NARRATION_OVER_SOURCE",
                      "sourceStartTimeSeconds":110.0,
                      "sourceEndTimeSeconds":113.0,
                      "durationSeconds":3,
                      "narrationText":"Then the attack comes.",
                      "captionStyle":"NORMAL",
                      "framing":"FIT_BLUR",
                      "storyPurpose":"bridge"
                    }
                  ]
                }
                """);

        when(fixture.repository.findFirstBySourceContentIdAndSourceFingerprintAndContextFingerprintAndCandidateKeyAndModelOrderByUpdatedAtDesc(
                86L,
                "source-fingerprint",
                "context-fingerprint",
                "candidate-1",
                "gpt-5.6-sol"
        )).thenReturn(Optional.of(legacyPlan));

        AnimeMomentHookCaptionVerificationContext result =
                fixture.service.captionVerificationContext(86L, "candidate-1");

        assertThat(result.sourceScenes()).hasSize(1);
        assertThat(result.sourceScenes().getFirst().likelyPartialEnd()).isTrue();
        assertThat(result.sourceScenes().getFirst().followingContext())
                .extracting(AnimeMomentHookCaptionVerificationContext.Word::effectiveText)
                .contains("count", "me", "in.");
    }

    @Test
    void finalPlanServiceAcceptsOnlyReviewedSource95WordsWhenEpisodeHasNone() throws Exception {
        var resource = getClass().getResourceAsStream(
                "/anime/approved-supplemental-source-words/source95-20261009.json"
        );
        assertThat(resource).isNotNull();
        ApprovedSupplementalSourceCaptionRegistry.Manifest manifest;
        try (resource) {
            manifest = new ObjectMapper().readValue(
                    resource,
                    ApprovedSupplementalSourceCaptionRegistry.Manifest.class
            );
        }
        var clip = manifest.clips().getFirst();
        var words = clip.words().stream()
                .map(w -> verified(
                        w.wordIndex(),
                        w.originalText(),
                        w.verifiedText(),
                        w.startTimeSeconds(),
                        w.endTimeSeconds(),
                        "Source95 approved local acoustic evidence #" + w.sourceDiagnosticIssue()
                ))
                .toList();

        AnimeEpisodeEditorialContextResponse previous = context(List.of());
        AnimeEpisodeEditorialContextResponse source95 =
                new AnimeEpisodeEditorialContextResponse(
                        previous.contextVersion(),
                        previous.contextFingerprint(),
                        95L,
                        "Jujutsu Kaisen S03E09",
                        previous.description(),
                        previous.sourceUrl(),
                        manifest.sourceFingerprint(),
                        previous.transcriptionConfigFingerprint(),
                        previous.episodeDurationSeconds(),
                        previous.transcript(),
                        previous.videoAnalysis()
                );
        Fixture fixture = fixture(source95);
        when(fixture.repository.saveAndFlush(any(AnimeMomentHookFinalEditorialPlan.class)))
                .thenAnswer(invocation -> invocation.getArgument(0));

        AnimeMomentHookFinalEditorialPlanSubmission source95Plan =
                new AnimeMomentHookFinalEditorialPlanSubmission(
                        manifest.sourceFingerprint(),
                        "context-fingerprint",
                        "candidate-1",
                        80,
                        800.0,
                        1200.0,
                        "Source95 original confession",
                        "Approved original English audio",
                        List.of(
                                sourceScene(
                                        0,
                                        clip.sourceStartTimeSeconds(),
                                        clip.sourceEndTimeSeconds(),
                                        words
                                ),
                                narrationScene(1, 900.0, 903.0, "The trial continues.")
                        )
                );
        var saved = fixture.service.submit(95L, source95Plan);
        assertThat(saved.plan().scenes().getFirst().sourceDialogueWords())
                .hasSize(12)
                .extracting(AnimeMomentHookFinalEditorialPlanSubmission.VerifiedSourceWord::verifiedText)
                .contains("Yeah.", "deny", "it.");

        var unsafeWithoutSourceWords = new AnimeMomentHookFinalEditorialPlanSubmission(
                manifest.sourceFingerprint(),
                "context-fingerprint",
                "candidate-1",
                80,
                800.0,
                1200.0,
                "Source95",
                "Missing speech captions",
                List.of(
                        sourceScene(0, clip.sourceStartTimeSeconds(), clip.sourceEndTimeSeconds(), List.of()),
                        narrationScene(1, 900.0, 903.0, "The trial continues.")
                )
        );
        assertThatThrownBy(() -> fixture.service.submit(95L, unsafeWithoutSourceWords))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("requires all verified words");
    }

    private Fixture fixture(AnimeEpisodeEditorialContextResponse context) {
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

        AnimeMomentHookEditorialPackageResponse editorialPackage = editorialPackage();
        AnimeMomentHookEditorialScriptResponse script = script();

        when(contextService.get(context.sourceContentId())).thenReturn(context);
        when(packageService.getCurrent(context.sourceContentId())).thenReturn(editorialPackage);
        when(scriptService.getCurrent(context.sourceContentId(), "candidate-1")).thenReturn(script);

        ObjectMapper objectMapper = new ObjectMapper();
        AnimeMomentHookFinalEditorialPlanService service =
                new AnimeMomentHookFinalEditorialPlanService(
                        repository,
                        contextService,
                        packageService,
                        scriptService,
                        properties,
                        objectMapper
                );

        String candidateFingerprint = sha256(objectMapper, editorialPackage.candidates().getFirst());
        String scriptFingerprint = sha256(objectMapper, script.script());

        return new Fixture(repository, service, candidateFingerprint, scriptFingerprint);
    }

    private AnimeEpisodeEditorialContextResponse context(
            List<AnimeEpisodeEditorialContextResponse.Word> words
    ) {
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
                        words.size(),
                        "",
                        words
                ),
                new AnimeEpisodeEditorialContextResponse.VideoAnalysis(
                        "anime-shot-v1",
                        60,
                        0,
                        List.of()
                )
        );
    }

    private AnimeEpisodeEditorialContextResponse.Word word(
            int index,
            String original,
            String effective,
            double start,
            double end
    ) {
        return new AnimeEpisodeEditorialContextResponse.Word(
                index,
                original,
                effective,
                start,
                end,
                0.75,
                !original.equals(effective),
                original.equals(effective) ? null : 0.99,
                original.equals(effective) ? null : "context correction",
                original.equals(effective) ? null : "gpt-5.6-sol"
        );
    }

    private AnimeMomentHookFinalEditorialPlanSubmission plan(
            AnimeMomentHookFinalEditorialPlanSubmission.Scene... scenes
    ) {
        return new AnimeMomentHookFinalEditorialPlanSubmission(
                "source-fingerprint",
                "context-fingerprint",
                "candidate-1",
                70,
                90.0,
                130.0,
                "Expanded self-contained story",
                "Quality gate",
                List.of(scenes)
        );
    }

    private AnimeMomentHookFinalEditorialPlanSubmission.Scene sourceScene(
            int order,
            double start,
            double end,
            List<AnimeMomentHookFinalEditorialPlanSubmission.VerifiedSourceWord> words
    ) {
        return new AnimeMomentHookFinalEditorialPlanSubmission.Scene(
                order,
                "SOURCE_AUDIO",
                start,
                end,
                null,
                null,
                null,
                "NORMAL",
                "FIT_BLUR",
                "source-" + order,
                false,
                false,
                words
        );
    }

    private AnimeMomentHookFinalEditorialPlanSubmission.Scene narrationScene(
            int order,
            double start,
            double end,
            String narration
    ) {
        return new AnimeMomentHookFinalEditorialPlanSubmission.Scene(
                order,
                "NARRATION_OVER_SOURCE",
                start,
                end,
                null,
                (int) Math.round(end - start),
                narration,
                "NORMAL",
                "FIT_BLUR",
                "narration-" + order,
                false,
                false,
                List.of()
        );
    }

    private AnimeMomentHookFinalEditorialPlanSubmission.VerifiedSourceWord verified(
            int index,
            String original,
            String verified,
            double start,
            double end,
            String reason
    ) {
        return new AnimeMomentHookFinalEditorialPlanSubmission.VerifiedSourceWord(
                index,
                original,
                verified,
                start,
                end,
                0.99,
                reason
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

    private String sha256(ObjectMapper mapper, Object value) {
        try {
            java.security.MessageDigest digest = java.security.MessageDigest.getInstance("SHA-256");
            digest.update(mapper.writeValueAsBytes(value));
            return java.util.HexFormat.of().formatHex(digest.digest());
        } catch (Exception exception) {
            throw new IllegalStateException(exception);
        }
    }

    private record Fixture(
            AnimeMomentHookFinalEditorialPlanRepository repository,
            AnimeMomentHookFinalEditorialPlanService service,
            String candidateFingerprint,
            String scriptFingerprint
    ) {
    }
}
