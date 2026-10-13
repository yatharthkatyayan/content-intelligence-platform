package com.yatharth.contentplatform.content.anime.moment.creative.finalplan;

import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.Test;

import java.io.InputStream;
import java.util.ArrayList;
import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

class ApprovedSupplementalSourceCaptionRegistryTests {

    private static final String RESOURCE =
            "/anime/approved-supplemental-source-words/source95-20261009.json";

    private ApprovedSupplementalSourceCaptionRegistry.Manifest manifest() throws Exception {
        try (InputStream in = getClass().getResourceAsStream(RESOURCE)) {
            assertThat(in).isNotNull();
            return new ObjectMapper().readValue(
                    in,
                    ApprovedSupplementalSourceCaptionRegistry.Manifest.class
            );
        }
    }

    private List<AnimeMomentHookFinalEditorialPlanSubmission.VerifiedSourceWord> words(
            ApprovedSupplementalSourceCaptionRegistry.Clip clip
    ) {
        return clip.words().stream()
                .map(w -> new AnimeMomentHookFinalEditorialPlanSubmission.VerifiedSourceWord(
                        w.wordIndex(),
                        w.originalText(),
                        w.verifiedText(),
                        w.startTimeSeconds(),
                        w.endTimeSeconds(),
                        w.lexicalVerificationConfidence(),
                        true,
                        "Review evidence: original dubbed CC and local acoustic source issue "
                                + w.sourceDiagnosticIssue()
                ))
                .toList();
    }

    private AnimeMomentHookFinalEditorialPlanSubmission.Scene scene(
            ApprovedSupplementalSourceCaptionRegistry.Clip clip,
            List<AnimeMomentHookFinalEditorialPlanSubmission.VerifiedSourceWord> words
    ) {
        return new AnimeMomentHookFinalEditorialPlanSubmission.Scene(
                1,
                "SOURCE_AUDIO",
                clip.sourceStartTimeSeconds(),
                clip.sourceEndTimeSeconds(),
                null,
                null,
                null,
                "NORMAL",
                "FIT_BLUR",
                "Original-dub confession and verdict",
                false,
                false,
                words
        );
    }

    @Test
    void acceptsExactlyTwoSourceBoundOriginalAudioClips() throws Exception {
        var approved = manifest();
        assertThat(approved.clips()).hasSize(2);
        assertThat(approved.clips().getFirst().words()).hasSize(12);
        assertThat(approved.clips().getLast().words()).hasSize(4);
        for (var clip : approved.clips()) {
            assertThat(ApprovedSupplementalSourceCaptionRegistry.verifyIfApproved(
                    approved.sourceContentId(),
                    approved.sourceFingerprint(),
                    scene(clip, words(clip))
            )).isTrue();
        }
    }

    @Test
    void refusesWrongEpisodeAndSourceFingerprint() throws Exception {
        var approved = manifest();
        var clip = approved.clips().getFirst();
        var scene = scene(clip, words(clip));
        assertThat(ApprovedSupplementalSourceCaptionRegistry.verifyIfApproved(
                86L, approved.sourceFingerprint(), scene
        )).isFalse();
        assertThat(ApprovedSupplementalSourceCaptionRegistry.verifyIfApproved(
                95L, "not-the-original-media-sha", scene
        )).isFalse();
    }

    @Test
    void missingCaptionsFailClosed() throws Exception {
        var approved = manifest();
        var clip = approved.clips().getFirst();
        assertThatThrownBy(() -> ApprovedSupplementalSourceCaptionRegistry.verifyIfApproved(
                approved.sourceContentId(), approved.sourceFingerprint(), scene(clip, List.of())
        )).isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("requires all verified words");
    }

    @Test
    void rejectsTamperedWordsAndInventedTiming() throws Exception {
        var approved = manifest();
        var clip = approved.clips().getFirst();
        var tokens = new ArrayList<>(words(clip));
        var first = tokens.getFirst();

        tokens.set(0, new AnimeMomentHookFinalEditorialPlanSubmission.VerifiedSourceWord(
                first.wordIndex(), first.originalText(), "NOT_YUJI",
                first.startTimeSeconds(), first.endTimeSeconds(),
                0.99, true, "Unapproved change"
        ));
        assertThatThrownBy(() -> ApprovedSupplementalSourceCaptionRegistry.verifyIfApproved(
                95L, approved.sourceFingerprint(), scene(clip, tokens)
        )).isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("Unapproved supplemental");

        tokens.set(0, new AnimeMomentHookFinalEditorialPlanSubmission.VerifiedSourceWord(
                first.wordIndex(), first.originalText(), first.verifiedText(),
                first.startTimeSeconds() + 0.08, first.endTimeSeconds(),
                0.99, true, "Invented local word time"
        ));
        assertThatThrownBy(() -> ApprovedSupplementalSourceCaptionRegistry.verifyIfApproved(
                95L, approved.sourceFingerprint(), scene(clip, tokens)
        )).isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("Unapproved supplemental");
    }

    @Test
    void rejectLowLexicalConfidenceAndHiddenApprovedSourceWord() throws Exception {
        var approved = manifest();
        var clip = approved.clips().getLast();
        var list = new ArrayList<>(words(clip));
        var word = list.getFirst();
        list.set(0, new AnimeMomentHookFinalEditorialPlanSubmission.VerifiedSourceWord(
                word.wordIndex(), word.originalText(), word.verifiedText(),
                word.startTimeSeconds(), word.endTimeSeconds(), 0.89, true, "Low confidence"
        ));
        assertThatThrownBy(() -> ApprovedSupplementalSourceCaptionRegistry.verifyIfApproved(
                95L, approved.sourceFingerprint(), scene(clip, list)
        )).isInstanceOf(IllegalArgumentException.class);

        list.set(0, new AnimeMomentHookFinalEditorialPlanSubmission.VerifiedSourceWord(
                word.wordIndex(), word.originalText(), word.verifiedText(),
                word.startTimeSeconds(), word.endTimeSeconds(), 0.99, false, "Hide verdict"
        ));
        assertThatThrownBy(() -> ApprovedSupplementalSourceCaptionRegistry.verifyIfApproved(
                95L, approved.sourceFingerprint(), scene(clip, list)
        )).isInstanceOf(IllegalArgumentException.class);
    }

    @Test
    void rejectsClipBoundaryShiftToSilentlyDropSpeech() throws Exception {
        var approved = manifest();
        var clip = approved.clips().getFirst();
        var attempted = scene(clip, words(clip));
        var shifted = new AnimeMomentHookFinalEditorialPlanSubmission.Scene(
                attempted.order(), attempted.type(),
                attempted.sourceStartTimeSeconds() + 0.4,
                attempted.sourceEndTimeSeconds(), attempted.sourceFrameTimeSeconds(),
                attempted.durationSeconds(), attempted.narrationText(),
                attempted.captionStyle(), attempted.framing(), attempted.storyPurpose(),
                attempted.intentionalPartialStart(), attempted.intentionalPartialEnd(),
                attempted.sourceDialogueWords()
        );
        assertThatThrownBy(() -> ApprovedSupplementalSourceCaptionRegistry.verifyIfApproved(
                95L, approved.sourceFingerprint(), shifted
        )).isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("must exactly match");
    }

    @Test
    void unrelatedSceneHasNoImplicitOverride() throws Exception {
        var approved = manifest();
        var selected = approved.clips().getFirst();
        var other = new AnimeMomentHookFinalEditorialPlanSubmission.Scene(
                7, "SOURCE_AUDIO", 1072.7, 1075.25, null, null, null,
                "NORMAL", "FIT_BLUR", "Question", false, false, List.of()
        );
        assertThat(ApprovedSupplementalSourceCaptionRegistry.verifyIfApproved(
                95L, approved.sourceFingerprint(), other
        )).isFalse();
        assertThat(ApprovedSupplementalSourceCaptionRegistry.isApprovedEvidenceFor(
                approved.sourceContentId(),
                approved.sourceFingerprint(),
                selected.sourceStartTimeSeconds(),
                selected.sourceEndTimeSeconds()
        )).isTrue();
    }
    @Test
    void source119OriginalIndexedAndOneToManyCorrectionClipsUseGenuineIdentity() throws Exception {
        String path = "/anime/approved-supplemental-source-words/source119-20261014.json";
        ApprovedSupplementalSourceCaptionRegistry.Manifest evidence;
        try (InputStream input = getClass().getResourceAsStream(path)) {
            evidence = new ObjectMapper().readValue(input,
                    ApprovedSupplementalSourceCaptionRegistry.Manifest.class);
        }
        for (int k : List.of(0, 1, 3)) {
            var clip = evidence.clips().get(k);
            var reviewed = clip.words().stream().map(w ->
                    new AnimeMomentHookFinalEditorialPlanSubmission.VerifiedSourceWord(
                            w.wordIndex(), w.originalText(), w.verifiedText(),
                            w.startTimeSeconds(), w.endTimeSeconds(), 0.99,
                            true, "P03 exact original English dub evidence",
                            w.supplementaryTokenId()
                    )).toList();
            assertThat(ApprovedSupplementalSourceCaptionRegistry.verifyIfApproved(
                    119L, evidence.sourceFingerprint(), scene(clip, reviewed)
            )).isTrue();
        }
        var yuta = evidence.clips().getFirst().words();
        assertThat(yuta.getFirst().wordIndex()).isEqualTo(1329);
        var granite = evidence.clips().get(1).words();
        assertThat(granite.getFirst().wordIndex()).isNull();
        assertThat(granite.getFirst().supplementaryTokenId()).isNotBlank();
        assertThat(granite.get(1).originalText()).isEqualTo("Blast!");
        var finalRyu = evidence.clips().get(3).words();
        assertThat(finalRyu.getFirst().wordIndex()).isEqualTo(1504);
    }

    @Test
    void source119SupplementalEightRealActorWordsRequireExactSourceClocksAndIds() throws Exception {
        String path = "/anime/approved-supplemental-source-words/source119-20261014.json";
        ApprovedSupplementalSourceCaptionRegistry.Manifest source119;
        try (InputStream input = getClass().getResourceAsStream(path)) {
            assertThat(input).isNotNull();
            source119 = new ObjectMapper().readValue(
                    input, ApprovedSupplementalSourceCaptionRegistry.Manifest.class);
        }
        assertThat(source119.sourceContentId()).isEqualTo(119L);
        assertThat(source119.clips()).hasSize(4);
        // Yuta indexed correction, Granite two-word one-to-many,
        // dessert eight P03 unindexed words, and Ryu indexed payoff.
        assertThat(source119.clips().getFirst().words()).hasSize(5);
        assertThat(source119.clips().get(1).words()).hasSize(2);
        assertThat(source119.clips().get(3).words()).hasSize(3);
        var clip = source119.clips().get(2);
        assertThat(clip.words()).hasSize(8);
        assertThat(clip.words().get(5).originalText()).isEqualTo("to");
        assertThat(clip.words().get(5).acousticScore()).isEqualTo(0.481);
        var supplied = clip.words().stream().map(w ->
                new AnimeMomentHookFinalEditorialPlanSubmission.VerifiedSourceWord(
                        null, w.originalText(), w.verifiedText(),
                        w.startTimeSeconds(), w.endTimeSeconds(),
                        0.99, true, "P03 corroborated original dubbed actor",
                        w.supplementaryTokenId()
                )).toList();
        var approved = scene(clip, supplied);
        assertThat(ApprovedSupplementalSourceCaptionRegistry.verifyIfApproved(
                119L, source119.sourceFingerprint(), approved)).isTrue();

        var tampered = new ArrayList<>(supplied);
        var word = tampered.get(5);
        tampered.set(5, new AnimeMomentHookFinalEditorialPlanSubmission.VerifiedSourceWord(
                5, word.originalText(), word.verifiedText(),
                word.startTimeSeconds(), word.endTimeSeconds(), 0.99, true,
                "Fake raw WhisperX index", word.supplementaryTokenId()
        ));
        assertThatThrownBy(() -> ApprovedSupplementalSourceCaptionRegistry.verifyIfApproved(
                119L, source119.sourceFingerprint(), scene(clip, tampered)
        )).isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("Unapproved supplemental");
        var timeChanged = new ArrayList<>(supplied);
        timeChanged.set(5, new AnimeMomentHookFinalEditorialPlanSubmission.VerifiedSourceWord(
                null, word.originalText(), word.verifiedText(),
                word.startTimeSeconds() + 0.025, word.endTimeSeconds(), 0.99, true,
                "Source timing invented", word.supplementaryTokenId()
        ));
        assertThatThrownBy(() -> ApprovedSupplementalSourceCaptionRegistry.verifyIfApproved(
                119L, source119.sourceFingerprint(), scene(clip, timeChanged)
        )).isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("Unapproved supplemental");
        assertThat(ApprovedSupplementalSourceCaptionRegistry.verifyIfApproved(
                95L, source119.sourceFingerprint(), approved)).isFalse();
    }

}
