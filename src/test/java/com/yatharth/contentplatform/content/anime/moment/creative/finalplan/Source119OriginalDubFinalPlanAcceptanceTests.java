package com.yatharth.contentplatform.content.anime.moment.creative.finalplan;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.source.anime.editorial.AnimeEpisodeEditorialContextResponse;
import org.junit.jupiter.api.Test;

import java.io.InputStream;
import java.util.List;

import static org.assertj.core.api.Assertions.assertThatCode;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.Mockito.CALLS_REAL_METHODS;
import static org.mockito.Mockito.mock;

/** Actual source119 P03 mismatch patterns: 1:1 timing correction, 3:2 lexical,
 * 0:8 original supplementary actor dialogue, and 1:1 original payoff.
 * Only reviewed, fingerprint-bound scene/word manifests may supersede raw ASR.
 */
class Source119OriginalDubFinalPlanAcceptanceTests {
    private static final String SOURCE_FINGERPRINT =
            "068449ae7f6024cd5230b693a0b0462486989a0bbb0783cd26aff1521a5c53cc";

    private ApprovedSupplementalSourceCaptionRegistry.Manifest manifest() throws Exception {
        try (InputStream input = getClass().getResourceAsStream(
                "/anime/approved-supplemental-source-words/source119-20261014.json")) {
            return new ObjectMapper().readValue(
                    input, ApprovedSupplementalSourceCaptionRegistry.Manifest.class);
        }
    }

    private AnimeEpisodeEditorialContextResponse.Word raw(
            int index, String text, double start, double end) {
        return new AnimeEpisodeEditorialContextResponse.Word(
                index, text, text, start, end, 0.80,
                false, null, null, null);
    }

    private AnimeEpisodeEditorialContextResponse context(String fingerprint) {
        // Deliberately keep the original indexed P03 WhisperX imperfections.
        // No synthetic "dessert" raw entries: all 8 were supplemental P03 words.
        var rawWords = List.of(
                raw(1329, "all", 1270.924, 1273.287),
                raw(1330, "right", 1273.367, 1273.547),
                raw(1331, "just", 1273.627, 1273.827),
                raw(1332, "this", 1273.867, 1274.048),
                raw(1333, "once", 1274.208, 1274.368),
                raw(1387, "Granted", 1333.594, 1334.334),
                raw(1388, "for", 1334.475, 1334.975),
                raw(1389, "last!", 1335.035, 1335.836),
                raw(1504, "I'm", 1489.863, 1490.004),
                raw(1505, "full", 1490.449, 1490.772),
                raw(1506, "now.", 1490.934, 1491.237));
        return new AnimeEpisodeEditorialContextResponse(
                "anime-editorial-context-v1", "context", 119L,
                "JJK English dub", "source119",
                "local-media:///source119.mkv", fingerprint,
                "transcript-config", 1710.0,
                new AnimeEpisodeEditorialContextResponse.Transcript(
                        "en", "WHISPER_X", "medium.en",
                        rawWords.size(), "", rawWords),
                new AnimeEpisodeEditorialContextResponse.VideoAnalysis(
                        "source-shots", 60, 0, List.of()));
    }

    private AnimeMomentHookFinalEditorialPlanSubmission.Scene scene(
            ApprovedSupplementalSourceCaptionRegistry.Clip clip) {
        var words = clip.words().stream().map(w ->
                new AnimeMomentHookFinalEditorialPlanSubmission.VerifiedSourceWord(
                        w.wordIndex(), w.originalText(), w.verifiedText(),
                        w.startTimeSeconds(), w.endTimeSeconds(),
                        0.99, true, "Authoritative P03 original dub plus local audio",
                        w.supplementaryTokenId()
                )).toList();
        return new AnimeMomentHookFinalEditorialPlanSubmission.Scene(
                0, "SOURCE_AUDIO",
                clip.sourceStartTimeSeconds(), clip.sourceEndTimeSeconds(),
                null, null, null, "NORMAL", "SQUARE_CINEMA",
                "Original source actor audio unchanged",
                false, false, words);
    }

    @Test
    void allFourSource119OriginalDubClipsPassRealFinalPlanWordGate() throws Exception {
        var service = mock(AnimeMomentHookFinalEditorialPlanService.class, CALLS_REAL_METHODS);
        var context = context(SOURCE_FINGERPRINT);
        var clips = manifest().clips();
        for (var clip : clips) {
            assertThatCode(() -> service.validateSourceDialogueVerification(
                    scene(clip), context)).doesNotThrowAnyException();
        }
    }

    @Test
    void source119ManifestMustNotBypassWrongFingerprintOrChangedWordClocks() throws Exception {
        var service = mock(AnimeMomentHookFinalEditorialPlanService.class, CALLS_REAL_METHODS);
        var dessert = manifest().clips().get(2);
        assertThatThrownBy(() -> service.validateSourceDialogueVerification(
                scene(dessert), context("wrong-original-media-source")))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("WhisperX has no words");
        var genuine = scene(dessert);
        var shifted = new AnimeMomentHookFinalEditorialPlanSubmission.Scene(
                genuine.order(), genuine.type(),
                genuine.sourceStartTimeSeconds() + 0.03,
                genuine.sourceEndTimeSeconds(), genuine.sourceFrameTimeSeconds(),
                genuine.durationSeconds(), genuine.narrationText(),
                genuine.captionStyle(), genuine.framing(), genuine.storyPurpose(),
                genuine.intentionalPartialStart(), genuine.intentionalPartialEnd(),
                genuine.sourceDialogueWords());
        assertThatThrownBy(() -> service.validateSourceDialogueVerification(
                shifted, context(SOURCE_FINGERPRINT)))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("must exactly match");
    }
}
