package com.yatharth.contentplatform.content.anime.moment.creative.finalplan;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.content.anime.moment.creative.finalplan.AnimeMomentHookFinalEditorialPlanSubmission.Scene;
import com.yatharth.contentplatform.content.anime.moment.creative.finalplan.AnimeMomentHookFinalEditorialPlanSubmission.VerifiedSourceWord;

import java.io.IOException;
import java.io.InputStream;
import java.util.List;
import java.util.Objects;

/**
 * Fail-closed, repository-reviewed acoustic words for spoken original-dub gaps
 * that the immutable whole-episode WhisperX transcript failed to time.
 *
 * This deliberately is NOT a generic request-provided override. Source windows,
 * fingerprint, original CC wording, timed waveform evidence and provenance must
 * exactly match the manifest shipped with the application. A reviewed manifest
 * must be committed for any future episode before its supplemental words can
 * be used. Normal indexed WhisperX caption verification is never bypassed.
 */
final class ApprovedSupplementalSourceCaptionRegistry {

    private static final List<String> RESOURCES = List.of(
            "/anime/approved-supplemental-source-words/source95-20261009.json",
            "/anime/approved-supplemental-source-words/source119-20261014.json"
    );
    private static final double TIME_EPSILON = 0.001;
    private static final double MIN_LEXICAL_CONFIDENCE = 0.90;
    private static final double MIN_ACOUSTIC_SCORE = 0.45;
    private static final List<Manifest> APPROVED = RESOURCES.stream()
            .map(ApprovedSupplementalSourceCaptionRegistry::load)
            .toList();

    private ApprovedSupplementalSourceCaptionRegistry() {
    }

    /**
     * Only use this when the selected SOURCE_AUDIO interval contains ZERO
     * immutable episode WhisperX words. Returns false if this episode/scene
     * isn't part of the approved exceptional evidence at all.
     *
     * An approved scene with missing/replaced or partial supplied words throws
     * rather than silently rendering authentic source dialogue without captions.
     */
    static boolean verifyIfApproved(
            Long sourceContentId,
            String sourceFingerprint,
            Scene scene
    ) {
        if (scene == null) {
            return false;
        }
        Manifest manifest = manifestFor(sourceContentId, sourceFingerprint);
        if (manifest == null) {
            return false;
        }

        for (Clip clip : manifest.clips()) {
            if (!overlaps(scene, clip)) {
                continue;
            }

            if (!sameTime(scene.sourceStartTimeSeconds(), clip.sourceStartTimeSeconds())
                    || !sameTime(scene.sourceEndTimeSeconds(), clip.sourceEndTimeSeconds())) {
                throw new IllegalArgumentException(
                        "Approved supplemental SOURCE_AUDIO caption window must exactly match "
                                + "the reviewed clip start/end. order=" + scene.order()
                );
            }
            List<VerifiedSourceWord> supplied = scene.sourceDialogueWords() == null
                    ? List.of()
                    : scene.sourceDialogueWords();
            if (supplied.size() != clip.words().size()) {
                throw new IllegalArgumentException(
                        "Approved supplemental SOURCE_AUDIO clip requires all verified words. order="
                                + scene.order()
                                + ", expectedWords=" + clip.words().size()
                                + ", suppliedWords=" + supplied.size()
                );
            }
            for (int position = 0; position < supplied.size(); position++) {
                VerifiedSourceWord word = supplied.get(position);
                ApprovedWord expected = clip.words().get(position);
                if (word == null
                        || !Objects.equals(word.wordIndex(), expected.wordIndex())
                        || !Objects.equals(
                                word.supplementaryTokenId(),
                                expected.supplementaryTokenId())
                        || !Objects.equals(word.originalText(), expected.originalText())
                        || !Objects.equals(word.verifiedText(), expected.verifiedText())
                        || !sameTime(word.startTimeSeconds(), expected.startTimeSeconds())
                        || !sameTime(word.endTimeSeconds(), expected.endTimeSeconds())
                        || !Boolean.TRUE.equals(word.display())
                        || word.confidence() == null
                        || !Double.isFinite(word.confidence())
                        || word.confidence() < MIN_LEXICAL_CONFIDENCE
                        || word.confidence() > 1.0) {
                    throw new IllegalArgumentException(
                            "Unapproved supplemental SOURCE_AUDIO word, text, timing, or confidence. order="
                                    + scene.order() + ", position=" + position
                    );
                }
            }
            return true;
        }
        return false;
    }

    static boolean isApprovedEvidenceFor(
            Long sourceContentId,
            String sourceFingerprint,
            double clipStart,
            double clipEnd
    ) {
        Manifest manifest = manifestFor(sourceContentId, sourceFingerprint);
        if (manifest == null) {
            return false;
        }
        return manifest.clips().stream().anyMatch(c ->
                Math.abs(c.sourceStartTimeSeconds() - clipStart) <= TIME_EPSILON
                        && Math.abs(c.sourceEndTimeSeconds() - clipEnd) <= TIME_EPSILON
        );
    }

    private static boolean overlaps(Scene scene, Clip clip) {
        return scene.sourceStartTimeSeconds() != null
                && scene.sourceEndTimeSeconds() != null
                && scene.sourceStartTimeSeconds() < clip.sourceEndTimeSeconds()
                && scene.sourceEndTimeSeconds() > clip.sourceStartTimeSeconds();
    }

    private static boolean sameTime(Double supplied, double expected) {
        return supplied != null
                && Double.isFinite(supplied)
                && Math.abs(supplied - expected) <= TIME_EPSILON;
    }

    private static Manifest manifestFor(Long sourceContentId, String sourceFingerprint) {
        return APPROVED.stream()
                .filter(m -> Objects.equals(sourceContentId, m.sourceContentId())
                        && Objects.equals(sourceFingerprint, m.sourceFingerprint()))
                .findFirst().orElse(null);
    }

    private static Manifest load(String resource) {
        try (InputStream stream =
                     ApprovedSupplementalSourceCaptionRegistry.class.getResourceAsStream(resource)) {
            if (stream == null) {
                throw new IllegalStateException("Missing reviewed supplemental captions: " + resource);
            }
            Manifest manifest = new ObjectMapper().readValue(stream, Manifest.class);
            requireValidManifest(manifest);
            return manifest;
        } catch (IOException failure) {
            throw new IllegalStateException("Unable to read reviewed supplemental caption manifest", failure);
        }
    }

    private static void requireValidManifest(Manifest manifest) {
        if (manifest == null
                || !"verified-source-audio-supplemental-v1".equals(manifest.schemaVersion())
                || manifest.sourceContentId() == null
                || manifest.sourceContentId() <= 0
                || manifest.sourceFingerprint() == null
                || !manifest.sourceFingerprint().matches("[0-9a-f]{64}")
                || manifest.verifiedTranscriptFingerprint() == null
                || !manifest.verifiedTranscriptFingerprint().matches("[0-9a-f]{64}")
                || manifest.sourceAudioStreamIndex() == null
                || manifest.sourceAudioStreamIndex() < 0
                || manifest.sourceEnglishCCStreamIndex() == null
                || manifest.sourceEnglishCCStreamIndex() < 0
                || manifest.clips() == null
                || manifest.clips().isEmpty()) {
            throw new IllegalStateException("Unreviewed supplemental caption manifest identity");
        }

        double previousEnd = -1.0;
        for (Clip clip : manifest.clips()) {
            if (clip == null
                    || !Double.isFinite(clip.sourceStartTimeSeconds())
                    || !Double.isFinite(clip.sourceEndTimeSeconds())
                    || clip.sourceStartTimeSeconds() < previousEnd
                    || clip.sourceEndTimeSeconds() <= clip.sourceStartTimeSeconds()
                    || clip.words() == null
                    || clip.words().isEmpty()) {
                throw new IllegalStateException("Invalid supplemental source clip bounds");
            }
            previousEnd = clip.sourceEndTimeSeconds();
            double priorWordEnd = clip.sourceStartTimeSeconds();
            int priorRawWordIndex = -1;
            StringBuilder spoken = new StringBuilder();
            for (int i = 0; i < clip.words().size(); i++) {
                ApprovedWord word = clip.words().get(i);
                if (word == null
                        || !(
                                (word.supplementaryTokenId() == null
                                        && word.wordIndex() != null
                                        && word.wordIndex() >= 0
                                        && word.wordIndex() > priorRawWordIndex)
                                || (word.supplementaryTokenId() != null
                                        && !word.supplementaryTokenId().isBlank()
                                        && word.supplementaryTokenId().length() <= 160
                                        && word.wordIndex() == null)
                        )
                        || word.originalText() == null
                        || word.originalText().isBlank()
                        || !word.originalText().equals(word.verifiedText())
                        || !Double.isFinite(word.startTimeSeconds())
                        || !Double.isFinite(word.endTimeSeconds())
                        || word.startTimeSeconds() < priorWordEnd - TIME_EPSILON
                        || word.endTimeSeconds() <= word.startTimeSeconds()
                        || word.endTimeSeconds() > clip.sourceEndTimeSeconds() + TIME_EPSILON
                        || !Double.isFinite(word.acousticScore())
                        || word.acousticScore() < MIN_ACOUSTIC_SCORE
                        || word.acousticScore() > 1.0
                        || word.lexicalVerificationConfidence() < MIN_LEXICAL_CONFIDENCE
                        || word.lexicalVerificationConfidence() > 1.0
                        || word.sourceDiagnosticIssue() <= 0
                        || word.alignmentMethod() == null
                        || word.alignmentMethod().isBlank()) {
                    throw new IllegalStateException(
                            "Supplemental acoustic evidence failed validation at clip word " + i
                    );
                }
                if (!spoken.isEmpty()) {
                    spoken.append(' ');
                }
                spoken.append(word.originalText());
                priorWordEnd = word.endTimeSeconds();
                if (word.wordIndex() != null) {
                    priorRawWordIndex = word.wordIndex();
                }
            }
            if (!spoken.toString().equals(clip.originalSourceQuote())) {
                throw new IllegalStateException("Supplemental source quote must match reviewed words");
            }
        }
    }

    record Manifest(
            String schemaVersion,
            String approvedBy,
            Long sourceContentId,
            String sourceFingerprint,
            String verifiedTranscriptFingerprint,
            Integer sourceAudioStreamIndex,
            Integer sourceEnglishCCStreamIndex,
            List<Clip> clips
    ) {
    }

    record Clip(
            double sourceStartTimeSeconds,
            double sourceEndTimeSeconds,
            String originalSourceQuote,
            List<ApprovedWord> words
    ) {
    }

    record ApprovedWord(
            Integer wordIndex,
            String originalText,
            String verifiedText,
            double startTimeSeconds,
            double endTimeSeconds,
            double acousticScore,
            double lexicalVerificationConfidence,
            int sourceDiagnosticIssue,
            String alignmentMethod,
            String supplementaryTokenId
    ) {
    }
}
