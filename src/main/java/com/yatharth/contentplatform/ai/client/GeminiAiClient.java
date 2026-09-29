package com.yatharth.contentplatform.ai.client;

import com.fasterxml.jackson.core.JsonParser;
import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.ai.AiClient;
import com.yatharth.contentplatform.ai.AiGenerationException;
import com.yatharth.contentplatform.ai.AiGenerationRequest;
import com.yatharth.contentplatform.ai.AiImageInput;
import com.yatharth.contentplatform.ai.AiRateLimitException;
import com.yatharth.contentplatform.ai.AiRequestLimiter;
import com.yatharth.contentplatform.ai.AiTransientException;
import com.yatharth.contentplatform.ai.AiVideoInput;
import com.yatharth.contentplatform.ai.config.AiProperties;
import lombok.RequiredArgsConstructor;
import org.springframework.context.annotation.Primary;
import org.springframework.http.HttpStatusCode;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientResponseException;

import java.time.Duration;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@Component
@Primary
@RequiredArgsConstructor
public class GeminiAiClient implements AiClient {

    private static final Duration CONNECT_TIMEOUT =
            Duration.ofSeconds(30);

    private static final Duration READ_TIMEOUT =
            Duration.ofMinutes(5);

    private static final Duration VIDEO_READ_TIMEOUT =
            Duration.ofMinutes(20);

    private static final int MAX_ATTEMPTS = 3;
    private static final int MAX_JSON_REPAIR_ATTEMPTS = 3;
    private static final int MAX_ERROR_BODY_LOG_CHARS = 2_000;
    private static final int MAX_JSON_REPAIR_LOG_CHARS = 1_000;

    private static final String TOO_MANY_TOOL_CALLS_MESSAGE =
            "Model generated too many tool calls. Please retry the request. "
                    + "If the issue persists, include this error message in the retry prompt "
                    + "to allow the model to call a valid number of tools.";

    private final AiProperties properties;
    private final ObjectMapper objectMapper;
    private final AiRequestLimiter aiRequestLimiter;

    private RestClient restClient(
            Duration readTimeout
    ) {

        return RestClient.builder()
                .baseUrl(properties.baseUrl())
                .requestFactory(
                        new org.springframework.http.client.SimpleClientHttpRequestFactory() {{
                            setConnectTimeout(CONNECT_TIMEOUT);
                            setReadTimeout(readTimeout);
                        }}
                )
                .build();
    }

    @Override
    public String generate(AiGenerationRequest request) {

        System.out.println(
                "[AI] GENERATION STARTED. MODEL = "
                        + properties.model()
        );

        for (int attempt = 1; attempt <= MAX_ATTEMPTS; attempt++) {

            System.out.println(
                    "[AI] ATTEMPT "
                            + attempt
                            + "/"
                            + MAX_ATTEMPTS
            );

            try {

                String result =
                        aiRequestLimiter.execute(
                                () -> generateOnce(request)
                        );

                System.out.println(
                        "[AI] GENERATION COMPLETED. ATTEMPT = "
                                + attempt
                );

                return result;

            } catch (AiRateLimitException exception) {

                System.out.println(
                        "[AI] RATE LIMITED. ATTEMPT = "
                                + attempt
                                + ", RETRY AFTER = "
                                + exception.getRetryAfterSeconds()
                                + "s"
                );

                if (attempt == MAX_ATTEMPTS) {
                    throw exception;
                }

                long retryAfterSeconds =
                        Math.max(
                                exception.getRetryAfterSeconds(),
                                15
                        );

                sleepSeconds(retryAfterSeconds);

            } catch (AiTransientException exception) {

                System.out.println(
                        "[AI] TRANSIENT FAILURE. ATTEMPT = "
                                + attempt
                                + ", reason="
                                + exception.getMessage()
                );

                if (attempt == MAX_ATTEMPTS) {
                    throw exception;
                }

                long delaySeconds =
                        Math.min(
                                1L << (attempt - 1),
                                5L
                        );

                sleepSeconds(delaySeconds);
            }
        }

        throw new AiGenerationException(
                "AI generation failed after retries"
        );
    }

    private String generateOnce(
            AiGenerationRequest request
    ) {
        return executeInteraction(
                request,
                InteractionMode.STRUCTURED,
                null,
                true,
                true
        );
    }

    private String executeInteraction(
            AiGenerationRequest request,
            InteractionMode mode,
            String recoveryInstruction,
            boolean allowStructuredFallback,
            boolean allowToolCallRecovery
    ) {

        Map<String, Object> requestBody =
                buildRequestBody(
                        request,
                        mode,
                        recoveryInstruction
                );

        System.out.println(
                "[AI] REQUEST STARTED. ENDPOINT = /interactions"
        );
        System.out.println(
                "[AI] REQUEST MODE. videoInputs="
                        + request.videoInputs().size()
                        + ", imageInputs="
                        + request.imageInputs().size()
                        + ", mode="
                        + mode
                        + ", toolCallRecovery="
                        + (recoveryInstruction != null)
        );

        long startTime =
                System.currentTimeMillis();

        try {

            String responseBody =
                    restClient(readTimeoutFor(request))
                            .post()
                            .uri("/interactions")
                            .header(
                                    "x-goog-api-key",
                                    properties.apiKey()
                            )
                            .contentType(
                                    MediaType.APPLICATION_JSON
                            )
                            .body(requestBody)
                            .retrieve()
                            .body(String.class);

            long elapsed =
                    System.currentTimeMillis()
                            - startTime;

            System.out.println(
                    "[AI] REQUEST COMPLETED IN "
                            + elapsed
                            + " ms"
            );

            JsonNode response =
                    objectMapper.readTree(responseBody);

            String text = extractText(response);

            if (mode == InteractionMode.VIDEO_MINIMAL) {
                return normalizeJsonObject(
                        text,
                        request.responseSchema()
                );
            }

            return text;

        } catch (RestClientResponseException exception) {

            HttpStatusCode status =
                    exception.getStatusCode();
            String errorBody =
                    exception.getResponseBodyAsString();

            System.out.println(
                    "[AI] HTTP ERROR. STATUS = "
                            + status.value()
            );
            System.out.println(
                    "[AI] HTTP ERROR BODY = "
                            + abbreviate(errorBody)
            );

            if (
                    allowStructuredFallback
                            && mode == InteractionMode.STRUCTURED
                            && hasVideoInputs(request)
                            && isInvalidRequest(status, errorBody)
            ) {
                System.out.println(
                        "[AI] VIDEO STRUCTURED REQUEST WAS REJECTED. "
                                + "Retrying with Google's minimal agentic-video request shape: "
                                + "model + video input + text input only."
                );

                return executeInteraction(
                        request,
                        InteractionMode.VIDEO_MINIMAL,
                        null,
                        false,
                        true
                );
            }

            if (
                    mode == InteractionMode.VIDEO_MINIMAL
                            && hasVideoInputs(request)
                            && isTooManyToolCalls(status, errorBody)
            ) {
                if (allowToolCallRecovery) {
                    System.out.println(
                            "[AI] AGENTIC VIDEO EXCEEDED GEMINI TOOL-CALL BUDGET. "
                                    + "Retrying once with Gemini's error message included in the prompt "
                                    + "and explicit bounded-navigation instructions."
                    );

                    return executeInteraction(
                            request,
                            InteractionMode.VIDEO_MINIMAL,
                            TOO_MANY_TOOL_CALLS_MESSAGE,
                            false,
                            false
                    );
                }

                throw new AiTransientException(
                        "Gemini agentic video exceeded its internal tool-call budget",
                        exception
                );
            }

            if (status.value() == 429) {

                throw new AiRateLimitException(
                        "Gemini API rate limit exceeded",
                        15,
                        exception
                );
            }

            if (status.is5xxServerError()) {

                throw new AiTransientException(
                        "Gemini API temporarily unavailable",
                        exception
                );
            }

            throw new AiGenerationException(
                    "Gemini API request failed: "
                            + abbreviate(errorBody),
                    exception
            );

        } catch (AiGenerationException exception) {

            throw exception;

        } catch (Exception exception) {

            System.out.println(
                    "[AI] REQUEST FAILED: "
                            + exception.getClass().getSimpleName()
                            + " - "
                            + exception.getMessage()
            );

            throw new AiTransientException(
                    "Failed to communicate with Gemini",
                    exception
            );
        }
    }

    private Map<String, Object> buildRequestBody(
            AiGenerationRequest request,
            InteractionMode mode,
            String recoveryInstruction
    ) {
        if (mode == InteractionMode.VIDEO_MINIMAL) {
            return buildMinimalVideoRequestBody(
                    request,
                    recoveryInstruction
            );
        }

        Map<String, Object> requestBody =
                new LinkedHashMap<>();

        requestBody.put(
                "model",
                properties.model()
        );
        requestBody.put(
                "system_instruction",
                request.systemPrompt()
        );
        requestBody.put(
                "input",
                buildStandardInput(request)
        );
        requestBody.put(
                "response_format",
                buildStructuredResponseFormat(
                        request.responseSchema()
                )
        );
        requestBody.put("store", false);

        return Map.copyOf(requestBody);
    }

    private Map<String, Object> buildMinimalVideoRequestBody(
            AiGenerationRequest request,
            String recoveryInstruction
    ) {
        if (!hasVideoInputs(request)) {
            throw new AiGenerationException(
                    "Minimal Gemini video request requires at least one video input"
            );
        }

        Map<String, Object> requestBody =
                new LinkedHashMap<>();

        requestBody.put(
                "model",
                properties.model()
        );
        requestBody.put(
                "input",
                buildMinimalVideoInput(
                        request,
                        recoveryInstruction
                )
        );

        // Deliberately omit system_instruction, response_format and store here.
        // This matches Google's documented minimal agentic-video Interactions
        // request shape and avoids coupling the provider's internal video tools
        // to structured-output envelope features that have produced 400s.
        return Map.copyOf(requestBody);
    }

    private Duration readTimeoutFor(
            AiGenerationRequest request
    ) {
        return hasVideoInputs(request)
                ? VIDEO_READ_TIMEOUT
                : READ_TIMEOUT;
    }

    private Object buildStandardInput(
            AiGenerationRequest request
    ) {

        boolean hasImages = request.imageInputs() != null
                && !request.imageInputs().isEmpty();

        boolean hasVideos = hasVideoInputs(request);

        if (!hasImages && !hasVideos) {
            return request.userPrompt();
        }

        List<Map<String, Object>> input =
                new ArrayList<>();

        if (hasVideos) {
            for (AiVideoInput videoInput : request.videoInputs()) {
                input.add(buildVideoInput(videoInput));
            }
        }

        input.add(
                Map.of(
                        "type",
                        "text",
                        "text",
                        request.userPrompt()
                )
        );

        for (AiImageInput imageInput : request.imageInputs()) {

            if (imageInput.label() != null
                    && !imageInput.label().isBlank()) {

                input.add(
                        Map.of(
                                "type",
                                "text",
                                "text",
                                "IMAGE LABEL: "
                                        + imageInput.label()
                        )
                );
            }

            input.add(
                    Map.of(
                            "type",
                            "image",
                            "mime_type",
                            imageInput.mimeType(),
                            "data",
                            imageInput.base64Data(),
                            "resolution",
                            "low"
                    )
            );
        }

        return List.copyOf(input);
    }

    private List<Map<String, Object>> buildMinimalVideoInput(
            AiGenerationRequest request,
            String recoveryInstruction
    ) {
        List<Map<String, Object>> input =
                new ArrayList<>();

        for (AiVideoInput videoInput : request.videoInputs()) {
            input.add(buildVideoInput(videoInput));
        }

        input.add(
                Map.of(
                        "type",
                        "text",
                        "text",
                        buildMinimalVideoPrompt(
                                request,
                                recoveryInstruction
                        )
                )
        );

        return List.copyOf(input);
    }

    private String buildMinimalVideoPrompt(
            AiGenerationRequest request,
            String recoveryInstruction
    ) {
        String schemaJson = serializeSchema(
                request.responseSchema()
        );

        StringBuilder prompt = new StringBuilder();

        prompt.append("SYSTEM INSTRUCTIONS:\n")
                .append(request.systemPrompt())
                .append("\n\nTASK:\n")
                .append(request.userPrompt())
                .append("\n\nOUTPUT CONTRACT:\n")
                .append("Return ONLY one valid JSON object. Do not use markdown fences. ")
                .append("The JSON must match this schema exactly:\n")
                .append(schemaJson)
                .append("\n\nAGENTIC VIDEO EXECUTION CONSTRAINTS:\n")
                .append("Use the video-processing tools selectively rather than exhaustively. ")
                .append("Do not scan or seek through every scene one-by-one. ")
                .append("First establish the broad episode narrative from the available video/audio context, ")
                .append("then inspect only the decisive moments needed to verify timestamps, anchors, reveals, ")
                .append("reactions, attacks, transformations and payoffs. ")
                .append("Prefer a smaller number of high-value timeline inspections and finish the answer ")
                .append("before exhausting the internal processing-call budget.");

        if (recoveryInstruction != null
                && !recoveryInstruction.isBlank()) {
            prompt.append("\n\nPREVIOUS GEMINI ERROR:\n")
                    .append(recoveryInstruction)
                    .append("\n\nRECOVERY REQUIREMENT:\n")
                    .append("This is the retry requested by that error. Complete the same task using fewer ")
                    .append("internal video-processing/tool calls. Do not repeat an exhaustive navigation ")
                    .append("strategy from the failed attempt. Prioritize story-level understanding and only ")
                    .append("target the minimum decisive timestamps required for a valid answer.");
        }

        return prompt.toString();
    }

    private Map<String, Object> buildVideoInput(
            AiVideoInput videoInput
    ) {
        if (videoInput == null
                || videoInput.uri() == null
                || videoInput.uri().isBlank()) {
            throw new AiGenerationException(
                    "Gemini video input requires a URI"
            );
        }

        Map<String, Object> video =
                new LinkedHashMap<>();

        video.put("type", "video");
        video.put("uri", videoInput.uri());

        if (videoInput.mimeType() != null
                && !videoInput.mimeType().isBlank()) {
            video.put("mime_type", videoInput.mimeType());
        }

        if (videoInput.processing() != null
                && !videoInput.processing().isBlank()) {
            video.put("processing", videoInput.processing());
        }

        return Map.copyOf(video);
    }

    private Map<String, Object> buildStructuredResponseFormat(
            Map<String, Object> responseSchema
    ) {
        Map<String, Object> responseFormat =
                new LinkedHashMap<>();

        responseFormat.put("type", "text");
        responseFormat.put("mime_type", "application/json");

        if (responseSchema != null
                && !responseSchema.isEmpty()) {
            responseFormat.put("schema", responseSchema);
        }

        return Map.copyOf(responseFormat);
    }

    private String serializeSchema(
            Map<String, Object> responseSchema
    ) {
        if (responseSchema == null
                || responseSchema.isEmpty()) {
            return "{\"type\":\"object\"}";
        }

        try {
            return objectMapper.writeValueAsString(
                    responseSchema
            );
        } catch (JsonProcessingException exception) {
            throw new AiGenerationException(
                    "Failed to serialize Gemini response schema",
                    exception
            );
        }
    }

    private boolean hasVideoInputs(
            AiGenerationRequest request
    ) {
        return request.videoInputs() != null
                && !request.videoInputs().isEmpty();
    }

    private boolean isInvalidRequest(
            HttpStatusCode status,
            String responseBody
    ) {
        if (status.value() != 400) {
            return false;
        }

        String normalized = normalizeError(responseBody);

        return normalized.contains("invalid_request")
                || normalized.contains("invalid argument");
    }

    private boolean isTooManyToolCalls(
            HttpStatusCode status,
            String responseBody
    ) {
        if (status.value() != 400) {
            return false;
        }

        String normalized = normalizeError(responseBody);

        return normalized.contains("too_many_tool_calls")
                || normalized.contains("too many tool calls")
                || (
                normalized.contains("model generated function call")
                        && normalized.contains("retry")
        );
    }

    private String normalizeError(
            String value
    ) {
        return value == null
                ? ""
                : value.toLowerCase();
    }

    private String abbreviate(
            String value
    ) {
        if (value == null || value.isBlank()) {
            return "<empty>";
        }

        String normalized = value.replaceAll("\\s+", " ").trim();

        if (normalized.length() <= MAX_ERROR_BODY_LOG_CHARS) {
            return normalized;
        }

        return normalized.substring(
                0,
                MAX_ERROR_BODY_LOG_CHARS
        ) + "...";
    }

    private String extractText(
            JsonNode response
    ) {

        if (response == null) {

            throw new AiGenerationException(
                    "Gemini response was empty"
            );
        }

        JsonNode steps =
                response.path("steps");

        if (!steps.isArray() || steps.isEmpty()) {

            throw new AiGenerationException(
                    "Gemini response did not contain steps"
            );
        }

        for (
                int i = steps.size() - 1;
                i >= 0;
                i--
        ) {

            JsonNode step =
                    steps.get(i);

            if (
                    !"model_output".equals(
                            step.path("type").asText()
                    )
            ) {
                continue;
            }

            JsonNode content =
                    step.path("content");

            if (!content.isArray()) {
                continue;
            }

            for (
                    int j = content.size() - 1;
                    j >= 0;
                    j--
            ) {

                JsonNode contentItem =
                        content.get(j);

                if (
                        !"text".equals(
                                contentItem
                                        .path("type")
                                        .asText()
                        )
                ) {
                    continue;
                }

                String text =
                        contentItem
                                .path("text")
                                .asText();

                if (!text.isBlank()) {
                    return text;
                }
            }
        }

        throw new AiGenerationException(
                "Gemini response did not contain text output"
        );
    }

    private String normalizeJsonObject(
            String text,
            Map<String, Object> responseSchema
    ) {
        if (text == null || text.isBlank()) {
            throw new AiGenerationException(
                    "Gemini video response was empty"
            );
        }

        String candidate = extractJsonObjectCandidate(text);

        try {
            return validateAndCanonicalizeJson(candidate);
        } catch (JsonProcessingException strictException) {
            System.out.println(
                    "[AI] VIDEO JSON STRICT PARSE FAILED. "
                            + parseLocation(strictException)
                            + " Trying conservative local JSON compatibility repair."
            );

            try {
                return parseJsonCompatibleSyntax(candidate);
            } catch (JsonProcessingException compatibleException) {
                System.out.println(
                        "[AI] VIDEO JSON LOCAL REPAIR FAILED. "
                                + parseLocation(compatibleException)
                                + " Falling back to a text-only structured JSON repair call."
                );
                System.out.println(
                        "[AI] VIDEO JSON RAW OUTPUT PREVIEW = "
                                + abbreviateForJsonRepair(candidate)
                );

                return repairJsonWithTextOnlyInteraction(
                        candidate,
                        responseSchema
                );
            }
        }
    }

    private String extractJsonObjectCandidate(
            String text
    ) {
        String normalized = text.trim();

        if (normalized.startsWith("```")) {
            int firstNewline = normalized.indexOf('\n');
            if (firstNewline >= 0) {
                normalized = normalized.substring(firstNewline + 1);
            }
            int closingFence = normalized.lastIndexOf("```");
            if (closingFence >= 0) {
                normalized = normalized.substring(0, closingFence);
            }
            normalized = normalized.trim();
        }

        int objectStart = normalized.indexOf('{');
        int objectEnd = normalized.lastIndexOf('}');

        if (objectStart < 0 || objectEnd <= objectStart) {
            throw new AiGenerationException(
                    "Gemini video response did not contain a JSON object"
            );
        }

        return normalized.substring(
                objectStart,
                objectEnd + 1
        );
    }

    private String validateAndCanonicalizeJson(
            String candidate
    ) throws JsonProcessingException {
        JsonNode parsed = objectMapper.readTree(candidate);

        if (!parsed.isObject()) {
            throw new AiGenerationException(
                    "Gemini video response JSON was not an object"
            );
        }

        return objectMapper.writeValueAsString(parsed);
    }

    @SuppressWarnings("deprecation")
    private String parseJsonCompatibleSyntax(
            String candidate
    ) throws JsonProcessingException {
        ObjectMapper compatibleMapper = objectMapper.copy();
        compatibleMapper.enable(
                JsonParser.Feature.ALLOW_UNQUOTED_FIELD_NAMES
        );
        compatibleMapper.enable(
                JsonParser.Feature.ALLOW_SINGLE_QUOTES
        );
        compatibleMapper.enable(
                JsonParser.Feature.ALLOW_TRAILING_COMMA
        );

        JsonNode parsed = compatibleMapper.readTree(candidate);

        if (!parsed.isObject()) {
            throw new AiGenerationException(
                    "Gemini video response JSON was not an object"
            );
        }

        System.out.println(
                "[AI] VIDEO JSON REPAIRED LOCALLY WITHOUT REANALYZING VIDEO."
        );

        return objectMapper.writeValueAsString(parsed);
    }

    private String repairJsonWithTextOnlyInteraction(
            String malformedJson,
            Map<String, Object> responseSchema
    ) {
        String repairPrompt = buildJsonRepairPrompt(
                malformedJson
        );

        Map<String, Object> requestBody =
                new LinkedHashMap<>();

        requestBody.put(
                "model",
                properties.model()
        );
        requestBody.put(
                "system_instruction",
                "You are a strict JSON syntax repairer. The input is the already-completed output "
                        + "of an expensive video analysis. Do not analyze the video, do not add facts, "
                        + "do not change timestamps or scores, and do not summarize. Repair only JSON "
                        + "syntax and structural formatting needed to satisfy the supplied schema."
        );
        requestBody.put(
                "input",
                repairPrompt
        );
        requestBody.put(
                "response_format",
                buildStructuredResponseFormat(responseSchema)
        );
        requestBody.put("store", false);

        for (int attempt = 1; attempt <= MAX_JSON_REPAIR_ATTEMPTS; attempt++) {
            System.out.println(
                    "[AI] JSON REPAIR REQUEST STARTED. attempt="
                            + attempt
                            + "/"
                            + MAX_JSON_REPAIR_ATTEMPTS
                            + ", videoInputs=0"
            );

            try {
                String responseBody =
                        restClient(READ_TIMEOUT)
                                .post()
                                .uri("/interactions")
                                .header(
                                        "x-goog-api-key",
                                        properties.apiKey()
                                )
                                .contentType(
                                        MediaType.APPLICATION_JSON
                                )
                                .body(Map.copyOf(requestBody))
                                .retrieve()
                                .body(String.class);

                JsonNode response =
                        objectMapper.readTree(responseBody);

                String repairedText =
                        extractText(response);

                String repairedCandidate =
                        extractJsonObjectCandidate(repairedText);

                String canonical =
                        validateAndCanonicalizeJson(repairedCandidate);

                System.out.println(
                        "[AI] JSON REPAIR COMPLETED WITHOUT REANALYZING VIDEO."
                );

                return canonical;

            } catch (RestClientResponseException exception) {
                HttpStatusCode status = exception.getStatusCode();
                String errorBody = exception.getResponseBodyAsString();

                System.out.println(
                        "[AI] JSON REPAIR HTTP ERROR. STATUS = "
                                + status.value()
                                + ", BODY = "
                                + abbreviate(errorBody)
                );

                if (status.value() == 429
                        || status.is5xxServerError()) {
                    if (attempt < MAX_JSON_REPAIR_ATTEMPTS) {
                        sleepSeconds(Math.min(attempt, 3));
                        continue;
                    }

                    throw new AiGenerationException(
                            "Gemini video analysis succeeded, but text-only JSON repair remained unavailable "
                                    + "after retries. Video analysis was not repeated.",
                            exception
                    );
                }

                throw new AiGenerationException(
                        "Gemini video analysis succeeded, but text-only JSON repair was rejected: "
                                + abbreviate(errorBody),
                        exception
                );

            } catch (JsonProcessingException exception) {
                throw new AiGenerationException(
                        "Gemini text-only JSON repair returned invalid JSON",
                        exception
                );
            }
        }

        throw new AiGenerationException(
                "Gemini text-only JSON repair failed"
        );
    }

    private String buildJsonRepairPrompt(
            String malformedJson
    ) {
        return """
                Repair the JSON syntax of the payload below.

                Rules:
                - Preserve every factual value from the supplied payload.
                - Preserve all timestamps, scores, booleans, strings, array entries and ordering.
                - Do not infer or add episode facts.
                - Do not re-analyze the source video.
                - Fix only invalid JSON syntax or schema formatting.
                - Return only the repaired JSON object.

                MALFORMED JSON:
                """ + malformedJson;
    }

    private String parseLocation(
            JsonProcessingException exception
    ) {
        if (exception == null || exception.getLocation() == null) {
            return "location=unknown.";
        }

        return "line="
                + exception.getLocation().getLineNr()
                + ", column="
                + exception.getLocation().getColumnNr()
                + ".";
    }

    private String abbreviateForJsonRepair(
            String value
    ) {
        if (value == null || value.isBlank()) {
            return "<empty>";
        }

        String normalized = value
                .replaceAll("\\s+", " ")
                .trim();

        if (normalized.length() <= MAX_JSON_REPAIR_LOG_CHARS) {
            return normalized;
        }

        return normalized.substring(
                0,
                MAX_JSON_REPAIR_LOG_CHARS
        ) + "...";
    }

    private void sleepSeconds(
            long seconds
    ) {

        try {

            Thread.sleep(
                    seconds * 1000
            );

        } catch (InterruptedException exception) {

            Thread.currentThread().interrupt();

            throw new AiTransientException(
                    "AI retry was interrupted",
                    exception
            );
        }
    }

    private enum InteractionMode {
        STRUCTURED,
        VIDEO_MINIMAL
    }
}
