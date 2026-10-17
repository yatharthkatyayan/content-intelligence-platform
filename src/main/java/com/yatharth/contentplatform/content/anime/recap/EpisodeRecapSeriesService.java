package com.yatharth.contentplatform.content.anime.recap;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.exception.InvalidOperationException;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.anime.transcript.verification.AnimeDubTranscriptVerificationResponse;
import com.yatharth.contentplatform.source.anime.transcript.verification.AnimeDubTranscriptVerificationService;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Objects;
import java.util.Set;

/**
 * Source-fingerprinted, restart-safe editorial blueprint for multi-part recap production.
 * NO rendering, YouTube write, automatic publication, media-worker enqueue or copyright
 * policy bypass takes place when a blueprint is submitted or read.
 */
@Service
@RequiredArgsConstructor
public class EpisodeRecapSeriesService {
    private static final double MAX_NAVIGATION_OVERLAP_SECONDS = 20.0;
    private static final double MAX_UNEXPLAINED_GAP_SECONDS = 30.0;

    private final EpisodeRecapSeriesRepository seriesRepository;
    private final EpisodeRecapPartRepository partRepository;
    private final SourceContentRepository sourceContentRepository;
    private final AnimeDubTranscriptVerificationService transcriptVerificationService;
    private final ObjectMapper objectMapper;

    @Transactional
    public EpisodeRecapSeriesResponse register(Long sourceContentId, EpisodeRecapSeriesSubmission submission) {
        if (sourceContentId == null || submission == null) {
            throw new IllegalArgumentException("Source and complete recap blueprint are required");
        }
        AnimeDubTranscriptVerificationResponse verified =
                transcriptVerificationService.getReady(sourceContentId);
        if (!Objects.equals(verified.sourceFingerprint(), submission.sourceFingerprint())) {
            throw new InvalidOperationException("Recap blueprint source fingerprint is stale");
        }

        // Serialize series registration per existing source to protect idempotence across callers.
        SourceContent source = sourceContentRepository.findByIdForUpdate(sourceContentId)
                .orElseThrow(() -> new ResourceNotFoundException("Source not found: " + sourceContentId));
        validate(submission, source.getDurationSeconds());
        var previous = seriesRepository
                .findBySourceContentIdAndSourceFingerprintAndSeriesRevision(
                        sourceContentId, verified.sourceFingerprint(), submission.seriesRevision());
        if (previous.isPresent()) {
            EpisodeRecapSeriesResponse current = toResponse(previous.get());
            if (!sameBlueprint(current, submission)) {
                throw new InvalidOperationException(
                        "Recap revision already exists with a different blueprint; use a new seriesRevision");
            }
            return current;
        }

        EpisodeRecapSeriesEntity series = new EpisodeRecapSeriesEntity();
        series.setSourceContentId(sourceContentId);
        series.setSourceFingerprint(verified.sourceFingerprint());
        series.setSeriesRevision(submission.seriesRevision());
        series.setStatus("DRAFT");
        series.setTotalParts(submission.parts().size());
        series.setRequiredBeatIdsJson(json(submission.requiredBeatIds()));
        series = seriesRepository.saveAndFlush(series);

        for (EpisodeRecapSeriesSubmission.Part entry : submission.parts()) {
            EpisodeRecapPartEntity part = new EpisodeRecapPartEntity();
            part.setSeriesId(series.getId());
            part.setPartNumber(entry.partNumber());
            part.setSourceStartSeconds(entry.sourceStartSeconds());
            part.setSourceEndSeconds(entry.sourceEndSeconds());
            part.setTargetDurationSeconds(entry.targetDurationSeconds());
            part.setTitle(entry.title().strip());
            part.setNarrationOutline(entry.narrationOutline().strip());
            part.setEndingHook(entry.endingHook().strip());
            part.setBeatIdsJson(json(entry.beatIds()));
            part.setStatus("DRAFT");
            partRepository.save(part);
        }
        partRepository.flush();
        return toResponse(series);
    }

    @Transactional(readOnly = true)
    public EpisodeRecapSeriesResponse get(Long sourceContentId, String revision) {
        AnimeDubTranscriptVerificationResponse verified =
                transcriptVerificationService.getReady(sourceContentId);
        EpisodeRecapSeriesEntity series = seriesRepository
                .findBySourceContentIdAndSourceFingerprintAndSeriesRevision(
                        sourceContentId, verified.sourceFingerprint(), revision)
                .orElseThrow(() -> new ResourceNotFoundException(
                        "No current recap-series revision: " + revision));
        return toResponse(series);
    }

    private void validate(EpisodeRecapSeriesSubmission plan, Integer sourceDuration) {
        if (plan.seriesRevision() == null
                || !plan.seriesRevision().matches("[a-zA-Z0-9._-]{1,64}")) {
            throw new IllegalArgumentException("seriesRevision must be a safe 1–64 character identifier");
        }
        List<EpisodeRecapSeriesSubmission.Part> parts = plan.parts();
        if (parts == null || parts.size() < 2 || parts.size() > 12) {
            throw new IllegalArgumentException("Recap series requires 2–12 chronological parts");
        }
        if (plan.requiredBeatIds() == null || plan.requiredBeatIds().isEmpty()) {
            throw new IllegalArgumentException("All mandatory episode beats must be listed");
        }
        Set<String> required = new HashSet<>();
        for (String id : plan.requiredBeatIds()) {
            validateBeatId(id);
            if (!required.add(id)) {
                throw new IllegalArgumentException("Duplicate required episode beat: " + id);
            }
        }
        Set<String> assigned = new HashSet<>();
        double previousStart = -1.0;
        double previousEnd = -1.0;
        for (int i = 0; i < parts.size(); i++) {
            var part = parts.get(i);
            if (part == null || part.partNumber() == null || part.partNumber() != i + 1) {
                throw new IllegalArgumentException("Recap parts must be in exact contiguous 1..N order");
            }
            double start = part.sourceStartSeconds() == null ? Double.NaN : part.sourceStartSeconds();
            double end = part.sourceEndSeconds() == null ? Double.NaN : part.sourceEndSeconds();
            if (!Double.isFinite(start) || !Double.isFinite(end) || start < 0 || end <= start
                    || (sourceDuration != null && end > sourceDuration + 0.5)) {
                throw new IllegalArgumentException("Invalid source range in Part " + (i + 1));
            }
            if (i == 0 && start > 10.0) {
                throw new IllegalArgumentException("Recap must begin with the episode setup, not a late highlight");
            }
            if (i > 0 && (start < previousStart || start < previousEnd - MAX_NAVIGATION_OVERLAP_SECONDS
                    || start > previousEnd + MAX_UNEXPLAINED_GAP_SECONDS || end <= previousEnd)) {
                throw new IllegalArgumentException(
                        "Non-chronological, repeated or unexplained chapter transition at Part " + (i + 1));
            }
            previousStart = start;
            previousEnd = end;
            if (part.targetDurationSeconds() == null
                    || part.targetDurationSeconds() < 1 || part.targetDurationSeconds() > 180) {
                throw new IllegalArgumentException("Each Short, including CTA, must fit 180 seconds");
            }
            requiredText(part.title(), 500, "title");
            requiredText(part.narrationOutline(), 6000, "narrationOutline");
            requiredText(part.endingHook(), 1000, "endingHook");
            if (part.beatIds() == null || part.beatIds().isEmpty()) {
                throw new IllegalArgumentException("Part " + (i + 1) + " has no story beats");
            }
            for (String id : part.beatIds()) {
                validateBeatId(id);
                if (!required.contains(id) || !assigned.add(id)) {
                    throw new IllegalArgumentException("Unrecognized or multiply assigned beat: " + id);
                }
            }
        }
        if (!required.equals(assigned)) {
            Set<String> omitted = new HashSet<>(required);
            omitted.removeAll(assigned);
            throw new IllegalArgumentException("Missing required story beats: " + omitted);
        }
    }

    private static String requiredText(String s, int limit, String field) {
        if (s == null || s.isBlank() || s.length() > limit) {
            throw new IllegalArgumentException(field + " must be nonblank and within " + limit + " characters");
        }
        return s;
    }

    private static void validateBeatId(String id) {
        if (id == null || !id.matches("[a-zA-Z0-9._-]{1,80}")) {
            throw new IllegalArgumentException("Invalid canonical beat identifier");
        }
    }

    private String json(List<String> ids) {
        try {
            return objectMapper.writeValueAsString(ids);
        } catch (JsonProcessingException e) {
            throw new IllegalStateException("Cannot serialize recap beat IDs", e);
        }
    }

    private List<String> beatIds(String json) {
        try {
            return objectMapper.readValue(json, new TypeReference<List<String>>() {});
        } catch (JsonProcessingException e) {
            throw new IllegalStateException("Stored recap beat IDs are invalid", e);
        }
    }

    private EpisodeRecapSeriesResponse toResponse(EpisodeRecapSeriesEntity series) {
        List<EpisodeRecapPartEntity> parts =
                partRepository.findBySeriesIdOrderByPartNumberAsc(series.getId());
        List<EpisodeRecapSeriesResponse.Part> details = new ArrayList<>();
        for (EpisodeRecapPartEntity part : parts) {
            // Publishing is user-only; without confirmed public next part do NOT claim it is live.
            boolean nextPartConfirmedLive = false;
            String closing = EpisodeRecapOutroPolicy.outroNarration(
                    part.getPartNumber(), series.getTotalParts(), nextPartConfirmedLive);
            details.add(new EpisodeRecapSeriesResponse.Part(
                    part.getId(), part.getPartNumber(), part.getSourceStartSeconds(),
                    part.getSourceEndSeconds(), part.getTargetDurationSeconds(),
                    part.getTitle(), part.getNarrationOutline(), part.getEndingHook(),
                    beatIds(part.getBeatIdsJson()), part.getStatus(), closing, closing,
                    nextPartConfirmedLive));
        }
        return new EpisodeRecapSeriesResponse(series.getId(), series.getSourceContentId(),
                series.getSourceFingerprint(), series.getSeriesRevision(),
                series.getStatus(), series.getTotalParts(),
                beatIds(series.getRequiredBeatIdsJson()), List.copyOf(details));
    }

    private static boolean sameBlueprint(EpisodeRecapSeriesResponse old, EpisodeRecapSeriesSubmission plan) {
        if (!old.requiredBeatIds().equals(plan.requiredBeatIds())
                || old.parts().size() != plan.parts().size()) {
            return false;
        }
        for (int i = 0; i < old.parts().size(); i++) {
            var saved = old.parts().get(i);
            var incoming = plan.parts().get(i);
            if (saved.partNumber() != incoming.partNumber()
                    || Double.compare(saved.sourceStartSeconds(), incoming.sourceStartSeconds()) != 0
                    || Double.compare(saved.sourceEndSeconds(), incoming.sourceEndSeconds()) != 0
                    || saved.targetDurationSeconds() != incoming.targetDurationSeconds()
                    || !saved.title().equals(incoming.title().strip())
                    || !saved.narrationOutline().equals(incoming.narrationOutline().strip())
                    || !saved.endingHook().equals(incoming.endingHook().strip())
                    || !saved.beatIds().equals(incoming.beatIds())) {
                return false;
            }
        }
        return true;
    }
}
