package com.yatharth.contentplatform.source.anime.intelligence;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.ai.AiClient;
import com.yatharth.contentplatform.ai.AiGenerationRequest;
import com.yatharth.contentplatform.ai.AiVideoInput;
import com.yatharth.contentplatform.ai.config.AiProperties;
import com.yatharth.contentplatform.source.entity.SourceContent;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Service
@RequiredArgsConstructor
@Slf4j
public class AnimeEpisodeIntelligenceService {

    private final AnimeEpisodeIntelligenceRepository repository;
    private final AiClient aiClient;
    private final ObjectMapper objectMapper;
    private final AiProperties aiProperties;
    private final AnimeEpisodeIntelligenceProperties properties;

    @Transactional
    public AnimeEpisodeIntelligenceResult analyze(
            SourceContent sourceContent,
            String sourceFingerprint,
            double episodeDurationSeconds,
            String geminiVideoUri,
            String mimeType
    ) {
        if (requiresExternalSubmission()) {
            throw new IllegalStateException(
                    "Episode Intelligence is configured for external submission"
            );
        }

        validateRequest(
                sourceContent,
                sourceFingerprint,
                episodeDurationSeconds,
                geminiVideoUri,
                mimeType
        );

        String analysisVersion = analysisVersion();
        String processingMode = requiredProperty(
                properties.processingMode(),
                "content.anime.intelligence.processing-mode"
        );
        String model = activeModel();

        AnimeEpisodeIntelligenceResult cached = findCached(
                sourceContent,
                sourceFingerprint
        );

        if (cached != null) {
            return cached;
        }

        log.info(
                "[ANIME-INTELLIGENCE] Full-episode Gemini analysis started. sourceContentId={}, durationSeconds={}, model={}, processingMode={}",
                sourceContent.getId(),
                episodeDurationSeconds,
                model,
                processingMode
        );

        AiGenerationRequest request = new AiGenerationRequest(
                systemPrompt(),
                userPrompt(sourceContent, episodeDurationSeconds),
                responseSchema(),
                List.of(),
                List.of(new AiVideoInput(
                        geminiVideoUri,
                        mimeType,
                        processingMode
                ))
        );

        String response = aiClient.generate(request);
        AnimeEpisodeIntelligenceResult result = normalizeResult(
                deserialize(response),
                episodeDurationSeconds
        );
        validateResult(result, episodeDurationSeconds);

        persist(
                sourceContent,
                sourceFingerprint,
                episodeDurationSeconds,
                analysisVersion,
                model,
                processingMode,
                result
        );

        log.info(
                "[ANIME-INTELLIGENCE] Full-episode Gemini analysis completed. sourceContentId={}, candidates={}, protectedMoments={}, storyBeats={}",
                sourceContent.getId(),
                result.candidateStories().size(),
                result.protectedMoments().size(),
                result.storyBeats().size()
        );

        return result;
    }

    @Transactional(readOnly = true)
    public AnimeEpisodeIntelligenceResult findCached(
            SourceContent sourceContent,
            String sourceFingerprint
    ) {
        if (sourceContent == null || sourceContent.getId() == null) {
            throw new IllegalArgumentException(
                    "Persisted source content is required for episode intelligence cache lookup"
            );
        }
        if (sourceFingerprint == null || sourceFingerprint.isBlank()) {
            throw new IllegalArgumentException(
                    "Source fingerprint is required for episode intelligence cache lookup"
            );
        }

        String analysisVersion = analysisVersion();
        String model = activeModel();

        AnimeEpisodeIntelligence cached = repository
                .findBySourceContentIdAndSourceFingerprintAndAnalysisVersionAndModel(
                        sourceContent.getId(),
                        sourceFingerprint,
                        analysisVersion,
                        model
                )
                .orElse(null);

        if (cached == null) {
            return null;
        }

        log.info(
                "[ANIME-INTELLIGENCE] Cache hit. sourceContentId={}, version={}, model={}, candidates={}, protectedMoments={}",
                sourceContent.getId(),
                analysisVersion,
                model,
                cached.getCandidateCount(),
                cached.getProtectedMomentCount()
        );

        return deserialize(cached.getIntelligenceJson());
    }

    public boolean requiresExternalSubmission() {
        return properties.providerOrDefault()
                == AnimeEpisodeIntelligenceProvider.EXTERNAL;
    }

    public String activeModel() {
        if (requiresExternalSubmission()) {
            return requiredProperty(
                    properties.externalModel(),
                    "content.anime.intelligence.external-model"
            );
        }

        return requiredProperty(
                aiProperties.model(),
                "ai.model"
        );
    }

    @Transactional
    public AnimeEpisodeIntelligenceResult importExternal(
            SourceContent sourceContent,
            String sourceFingerprint,
            double episodeDurationSeconds,
            AnimeEpisodeIntelligenceResult submittedResult
    ) {
        if (!requiresExternalSubmission()) {
            throw new IllegalStateException(
                    "External Episode Intelligence submission is not enabled"
            );
        }

        validateSourceIdentity(
                sourceContent,
                sourceFingerprint,
                episodeDurationSeconds
        );

        AnimeEpisodeIntelligenceResult cached = findCached(
                sourceContent,
                sourceFingerprint
        );
        if (cached != null) {
            return cached;
        }

        AnimeEpisodeIntelligenceResult result = normalizeResult(
                submittedResult,
                episodeDurationSeconds
        );
        validateResult(result, episodeDurationSeconds);

        String model = activeModel();
        persist(
                sourceContent,
                sourceFingerprint,
                episodeDurationSeconds,
                analysisVersion(),
                model,
                "external-editorial",
                result
        );

        log.info(
                "[ANIME-INTELLIGENCE] External episode intelligence accepted. sourceContentId={}, model={}, candidates={}, protectedMoments={}, storyBeats={}",
                sourceContent.getId(),
                model,
                result.candidateStories().size(),
                result.protectedMoments().size(),
                result.storyBeats().size()
        );

        return result;
    }

    @Transactional(readOnly = true)
    public AnimeEpisodeIntelligenceResult latest(Long sourceContentId) {
        AnimeEpisodeIntelligence entity = repository
                .findTopBySourceContentIdOrderByCreatedAtDesc(sourceContentId)
                .orElse(null);

        return entity == null
                ? null
                : deserialize(entity.getIntelligenceJson());
    }

    private String systemPrompt() {
        return """
                You are the Episode Intelligence stage for an anime Shorts editing system.

                Watch and understand the ENTIRE dubbed anime episode as a story, not merely as a transcript.
                Use dialogue, visuals, action, reaction shots, reveals, transformations, attacks, pauses,
                character interactions and consequences together.

                Your job is to identify coherent mini-stories that can later be compressed into original,
                commentary-driven Shorts while preserving the anime moments that viewers must actually
                experience with the original source audio.

                CRITICAL EDITORIAL RULES:

                1. Do not treat the episode as isolated highlight clips. Candidate stories must have a
                   coherent setup -> development -> payoff or reveal/reversal arc.
                2. Identify SOURCE ANCHORS inside each candidate. These are the original anime moments
                   the viewer should experience directly rather than hear paraphrased by narration.
                3. Mark major reveal lines, named attacks, transformations, emotional reactions, reversals,
                   impact/payoff moments and other decisive story beats as mustExperience when appropriate.
                4. preserveSourceAudio must be true when the original dialogue, performance, sound design,
                   reaction or impact is materially important to the moment.
                5. The later application will derive compressible gaps between anchors. Do NOT invent
                   narration or micromanage narration timestamps here.
                6. Prefer complete narrative ranges. A candidate may span several minutes of the episode
                   if that is what is required for the mini-story to make sense.
                7. protectedMoments are episode-level moments that must not be silently replaced by generated
                   narration. Examples include a decisive reveal line such as a weapon name, a transformation,
                   an important attack/payoff, a critical reaction, or the answer to a suspense setup.
                8. Candidate scores are descriptive only. Do not reject weak candidates merely to keep the
                   list small; return the strongest distinct story opportunities you can support from the video.
                9. Timestamp ranges must refer to the supplied video timeline and must be chronological.
                10. Every sourceAnchor must fall inside its candidateStory startTimeSeconds/endTimeSeconds range.
                    If an important anchor is required for the story, expand the candidateStory range to contain it.
                11. Return only JSON matching the supplied schema.
                """;
    }

    private String userPrompt(
            SourceContent sourceContent,
            double episodeDurationSeconds
    ) {
        return """
                Analyze this full dubbed anime episode for the Anime Moment Hook pipeline.

                SOURCE CONTENT ID: %s
                TITLE: %s
                DESCRIPTION: %s
                EPISODE DURATION SECONDS: %.3f

                Produce:
                - a concise whole-episode summary;
                - the major chronological story beats;
                - 2 to 8 distinct candidateStories when the episode supports them;
                - sourceAnchors for each candidate story;
                - episode-level protectedMoments for decisive source-audio moments.

                Candidate ranges should be broad enough to preserve story completeness. The later editing
                system may compress low-information connective material, but it must retain important anchors.

                For sourceAnchors, role should use one of:
                SETUP, REVEAL, REACTION, ACTION, REVERSAL, PAYOFF, EXPLANATION, CLIFFHANGER.

                For protectedMoments, type should use one of:
                DIALOGUE_REVEAL, NAMED_ATTACK, TRANSFORMATION, ACTION_PAYOFF, REACTION,
                REVERSAL, EMOTIONAL_BEAT, CLIFFHANGER, OTHER.

                candidateScore and importanceScore must be numbers from 0.0 to 1.0.
                """.formatted(
                sourceContent.getId(),
                value(sourceContent.getTitle()),
                value(sourceContent.getDescription()),
                episodeDurationSeconds
        );
    }

    private Map<String, Object> responseSchema() {
        Map<String, Object> storyBeat = objectSchema(
                Map.of(
                        "startTimeSeconds", numberSchema(),
                        "endTimeSeconds", numberSchema(),
                        "type", stringSchema(),
                        "summary", stringSchema(),
                        "importanceScore", scoreSchema()
                ),
                List.of(
                        "startTimeSeconds",
                        "endTimeSeconds",
                        "type",
                        "summary",
                        "importanceScore"
                )
        );

        Map<String, Object> sourceAnchor = objectSchema(
                Map.of(
                        "startTimeSeconds", numberSchema(),
                        "endTimeSeconds", numberSchema(),
                        "role", stringSchema(),
                        "description", stringSchema(),
                        "preserveSourceAudio", booleanSchema(),
                        "mustExperience", booleanSchema()
                ),
                List.of(
                        "startTimeSeconds",
                        "endTimeSeconds",
                        "role",
                        "description",
                        "preserveSourceAudio",
                        "mustExperience"
                )
        );

        Map<String, Object> candidateStory = objectSchema(
                Map.of(
                        "title", stringSchema(),
                        "startTimeSeconds", numberSchema(),
                        "endTimeSeconds", numberSchema(),
                        "storySummary", stringSchema(),
                        "hookPotential", stringSchema(),
                        "candidateScore", scoreSchema(),
                        "sourceAnchors", arraySchema(sourceAnchor, 1, 20)
                ),
                List.of(
                        "title",
                        "startTimeSeconds",
                        "endTimeSeconds",
                        "storySummary",
                        "hookPotential",
                        "candidateScore",
                        "sourceAnchors"
                )
        );

        Map<String, Object> protectedMoment = objectSchema(
                Map.of(
                        "startTimeSeconds", numberSchema(),
                        "endTimeSeconds", numberSchema(),
                        "type", stringSchema(),
                        "description", stringSchema(),
                        "preserveSourceAudio", booleanSchema()
                ),
                List.of(
                        "startTimeSeconds",
                        "endTimeSeconds",
                        "type",
                        "description",
                        "preserveSourceAudio"
                )
        );

        return objectSchema(
                Map.of(
                        "episodeSummary", stringSchema(),
                        "storyBeats", arraySchema(storyBeat, 1, 80),
                        "candidateStories", arraySchema(candidateStory, 0, 8),
                        "protectedMoments", arraySchema(protectedMoment, 0, 80)
                ),
                List.of(
                        "episodeSummary",
                        "storyBeats",
                        "candidateStories",
                        "protectedMoments"
                )
        );
    }

    private Map<String, Object> objectSchema(
            Map<String, Object> properties,
            List<String> required
    ) {
        Map<String, Object> schema = new HashMap<>();
        schema.put("type", "object");
        schema.put("properties", properties);
        schema.put("required", required);
        return schema;
    }

    private Map<String, Object> arraySchema(
            Map<String, Object> itemSchema,
            int minItems,
            int maxItems
    ) {
        return Map.of(
                "type", "array",
                "items", itemSchema,
                "minItems", minItems,
                "maxItems", maxItems
        );
    }

    private Map<String, Object> stringSchema() {
        return Map.of("type", "string");
    }

    private Map<String, Object> numberSchema() {
        return Map.of("type", "number");
    }

    private Map<String, Object> scoreSchema() {
        return Map.of(
                "type", "number",
                "minimum", 0.0,
                "maximum", 1.0
        );
    }

    private Map<String, Object> booleanSchema() {
        return Map.of("type", "boolean");
    }

    private AnimeEpisodeIntelligenceResult deserialize(String json) {
        try {
            return objectMapper.readValue(
                    json,
                    AnimeEpisodeIntelligenceResult.class
            );
        } catch (JsonProcessingException exception) {
            throw new IllegalStateException(
                    "Failed to parse anime episode intelligence JSON",
                    exception
            );
        }
    }

    private String serialize(AnimeEpisodeIntelligenceResult result) {
        try {
            return objectMapper.writeValueAsString(result);
        } catch (JsonProcessingException exception) {
            throw new IllegalStateException(
                    "Failed to serialize anime episode intelligence JSON",
                    exception
            );
        }
    }

    private void persist(
            SourceContent sourceContent,
            String sourceFingerprint,
            double episodeDurationSeconds,
            String analysisVersion,
            String model,
            String processingMode,
            AnimeEpisodeIntelligenceResult result
    ) {
        AnimeEpisodeIntelligence entity = new AnimeEpisodeIntelligence();
        entity.setSourceContentId(sourceContent.getId());
        entity.setSourceFingerprint(sourceFingerprint);
        entity.setAnalysisVersion(analysisVersion);
        entity.setModel(model);
        entity.setProcessingMode(processingMode);
        entity.setEpisodeDurationSeconds(episodeDurationSeconds);
        entity.setCandidateCount(result.candidateStories().size());
        entity.setProtectedMomentCount(result.protectedMoments().size());
        entity.setIntelligenceJson(serialize(result));
        repository.saveAndFlush(entity);
    }

    private String analysisVersion() {
        return requiredProperty(
                properties.analysisVersion(),
                "content.anime.intelligence.analysis-version"
        );
    }

    private void validateSourceIdentity(
            SourceContent sourceContent,
            String sourceFingerprint,
            double episodeDurationSeconds
    ) {
        if (sourceContent == null || sourceContent.getId() == null) {
            throw new IllegalArgumentException(
                    "Persisted source content is required for episode intelligence"
            );
        }
        if (sourceFingerprint == null || sourceFingerprint.isBlank()) {
            throw new IllegalArgumentException(
                    "Source fingerprint is required for episode intelligence"
            );
        }
        if (!Double.isFinite(episodeDurationSeconds)
                || episodeDurationSeconds <= 0) {
            throw new IllegalArgumentException(
                    "Episode duration must be positive for episode intelligence"
            );
        }
    }

    private void validateRequest(
            SourceContent sourceContent,
            String sourceFingerprint,
            double episodeDurationSeconds,
            String geminiVideoUri,
            String mimeType
    ) {
        validateSourceIdentity(
                sourceContent,
                sourceFingerprint,
                episodeDurationSeconds
        );

        if (geminiVideoUri == null || geminiVideoUri.isBlank()) {
            throw new IllegalArgumentException(
                    "Gemini video URI is required for episode intelligence"
            );
        }
        if (mimeType == null || !mimeType.startsWith("video/")) {
            throw new IllegalArgumentException(
                    "A video MIME type is required for episode intelligence"
            );
        }
    }

    private AnimeEpisodeIntelligenceResult normalizeResult(
            AnimeEpisodeIntelligenceResult result,
            double episodeDurationSeconds
    ) {
        if (result == null || result.candidateStories() == null) {
            return result;
        }

        List<AnimeEpisodeIntelligenceResult.CandidateStory> normalizedCandidates =
                result.candidateStories().stream()
                        .map(candidate -> normalizeCandidateRange(
                                candidate,
                                episodeDurationSeconds
                        ))
                        .toList();

        return new AnimeEpisodeIntelligenceResult(
                result.episodeSummary(),
                result.storyBeats(),
                normalizedCandidates,
                result.protectedMoments()
        );
    }

    private AnimeEpisodeIntelligenceResult.CandidateStory normalizeCandidateRange(
            AnimeEpisodeIntelligenceResult.CandidateStory candidate,
            double episodeDurationSeconds
    ) {
        if (candidate == null
                || candidate.sourceAnchors() == null
                || candidate.sourceAnchors().isEmpty()
                || !isValidRepairRange(
                        candidate.startTimeSeconds(),
                        candidate.endTimeSeconds(),
                        episodeDurationSeconds
                )) {
            return candidate;
        }

        double normalizedStart = candidate.startTimeSeconds();
        double normalizedEnd = candidate.endTimeSeconds();

        for (AnimeEpisodeIntelligenceResult.SourceAnchor anchor : candidate.sourceAnchors()) {
            if (!isValidRepairAnchor(anchor, episodeDurationSeconds)) {
                // Leave malformed anchors untouched. validateResult(...) must still
                // reject invalid Gemini output rather than silently repairing it.
                continue;
            }

            normalizedStart = Math.min(
                    normalizedStart,
                    anchor.startTimeSeconds()
            );
            normalizedEnd = Math.max(
                    normalizedEnd,
                    anchor.endTimeSeconds()
            );
        }

        if (Double.compare(normalizedStart, candidate.startTimeSeconds()) == 0
                && Double.compare(normalizedEnd, candidate.endTimeSeconds()) == 0) {
            return candidate;
        }

        // Candidate boundaries are renderer/planner bookkeeping. The source anchors
        // are the actual AI editorial decisions, so preserve the anchors and expand
        // the containing candidate range instead of discarding the whole episode
        // intelligence result because Gemini made the container slightly too narrow.
        log.warn(
                "[ANIME-INTELLIGENCE] Expanded candidate story range to contain AI-selected source anchors. title={}, originalRange={}-{}, normalizedRange={}-{}",
                candidate.title(),
                candidate.startTimeSeconds(),
                candidate.endTimeSeconds(),
                normalizedStart,
                normalizedEnd
        );

        return new AnimeEpisodeIntelligenceResult.CandidateStory(
                candidate.title(),
                normalizedStart,
                normalizedEnd,
                candidate.storySummary(),
                candidate.hookPotential(),
                candidate.candidateScore(),
                candidate.sourceAnchors()
        );
    }

    private boolean isValidRepairAnchor(
            AnimeEpisodeIntelligenceResult.SourceAnchor anchor,
            double episodeDurationSeconds
    ) {
        return anchor != null
                && isValidRepairRange(
                        anchor.startTimeSeconds(),
                        anchor.endTimeSeconds(),
                        episodeDurationSeconds
                );
    }

    private boolean isValidRepairRange(
            double start,
            double end,
            double episodeDurationSeconds
    ) {
        return Double.isFinite(start)
                && Double.isFinite(end)
                && start >= 0.0
                && end > start
                && end <= episodeDurationSeconds + 1.0;
    }

    private void validateResult(
            AnimeEpisodeIntelligenceResult result,
            double episodeDurationSeconds
    ) {
        if (result == null) {
            throw new IllegalStateException(
                    "Episode intelligence result is empty"
            );
        }
        if (result.episodeSummary() == null
                || result.episodeSummary().isBlank()) {
            throw new IllegalStateException(
                    "Episode intelligence summary is required"
            );
        }
        if (result.storyBeats() == null
                || result.candidateStories() == null
                || result.protectedMoments() == null) {
            throw new IllegalStateException(
                    "Episode intelligence lists must not be null"
            );
        }

        for (AnimeEpisodeIntelligenceResult.StoryBeat beat : result.storyBeats()) {
            validateRange(
                    beat.startTimeSeconds(),
                    beat.endTimeSeconds(),
                    episodeDurationSeconds,
                    "story beat"
            );
            validateScore(beat.importanceScore(), "story beat importanceScore");
        }

        for (AnimeEpisodeIntelligenceResult.CandidateStory candidate : result.candidateStories()) {
            validateRange(
                    candidate.startTimeSeconds(),
                    candidate.endTimeSeconds(),
                    episodeDurationSeconds,
                    "candidate story"
            );
            validateScore(candidate.candidateScore(), "candidateScore");

            if (candidate.sourceAnchors() == null
                    || candidate.sourceAnchors().isEmpty()) {
                throw new IllegalStateException(
                        "Every episode-intelligence candidate requires at least one source anchor"
                );
            }

            for (AnimeEpisodeIntelligenceResult.SourceAnchor anchor : candidate.sourceAnchors()) {
                validateRange(
                        anchor.startTimeSeconds(),
                        anchor.endTimeSeconds(),
                        episodeDurationSeconds,
                        "source anchor"
                );
                if (anchor.startTimeSeconds() < candidate.startTimeSeconds() - 0.5
                        || anchor.endTimeSeconds() > candidate.endTimeSeconds() + 0.5) {
                    throw new IllegalStateException(
                            "Episode-intelligence source anchor falls outside its candidate story range"
                    );
                }
                if (anchor.mustExperience() && !anchor.preserveSourceAudio()) {
                    throw new IllegalStateException(
                            "mustExperience source anchors must preserve source audio"
                    );
                }
            }
        }

        for (AnimeEpisodeIntelligenceResult.ProtectedMoment moment : result.protectedMoments()) {
            validateRange(
                    moment.startTimeSeconds(),
                    moment.endTimeSeconds(),
                    episodeDurationSeconds,
                    "protected moment"
            );
            if (!moment.preserveSourceAudio()) {
                throw new IllegalStateException(
                        "Protected episode moments must preserve source audio"
                );
            }
        }
    }

    private void validateRange(
            double start,
            double end,
            double episodeDurationSeconds,
            String label
    ) {
        if (!Double.isFinite(start)
                || !Double.isFinite(end)
                || start < 0
                || end <= start
                || end > episodeDurationSeconds + 1.0) {
            throw new IllegalStateException(
                    "Invalid " + label + " timestamp range: " + start + "-" + end
            );
        }
    }

    private void validateScore(double score, String label) {
        if (!Double.isFinite(score) || score < 0.0 || score > 1.0) {
            throw new IllegalStateException(
                    label + " must be between 0.0 and 1.0"
            );
        }
    }

    private String requiredProperty(String value, String propertyName) {
        if (value == null || value.isBlank()) {
            throw new IllegalStateException(
                    propertyName + " is not configured"
            );
        }
        return value;
    }

    private String value(String value) {
        return value == null ? "" : value;
    }
}



