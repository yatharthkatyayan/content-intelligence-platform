package com.yatharth.contentplatform.ai.client;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import com.yatharth.contentplatform.ai.AiGenerationRequest;
import com.yatharth.contentplatform.ai.AiRequestLimiter;
import com.yatharth.contentplatform.ai.AiVideoInput;
import com.yatharth.contentplatform.ai.config.AiProperties;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;

import java.io.IOException;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.atomic.AtomicInteger;

import static org.assertj.core.api.Assertions.assertThat;

class GeminiAiClientTests {

    private HttpServer server;

    @AfterEach
    void stopServer() {
        if (server != null) {
            server.stop(0);
        }
    }

    @Test
    void agenticVideoFallsBackToMinimalDocumentedRequestWhenStructuredRequestIsRejected()
            throws Exception {

        ObjectMapper objectMapper = new ObjectMapper();
        AtomicInteger requestCount = new AtomicInteger();
        List<JsonNode> requestBodies = new ArrayList<>();

        server = HttpServer.create(
                new InetSocketAddress("127.0.0.1", 0),
                0
        );
        server.createContext(
                "/interactions",
                exchange -> {
                    byte[] requestBytes = exchange.getRequestBody().readAllBytes();
                    requestBodies.add(objectMapper.readTree(requestBytes));

                    int count = requestCount.incrementAndGet();

                    if (count == 1) {
                        writeJson(
                                exchange,
                                400,
                                invalidRequestError()
                        );
                        return;
                    }

                    writeJson(
                            exchange,
                            200,
                            successResponse(
                                    "```json\n{\"episodeSummary\":\"ok\"}\n```"
                            )
                    );
                }
        );
        server.start();

        GeminiAiClient client = client(
                objectMapper,
                server.getAddress().getPort()
        );

        String result = client.generate(request());

        assertThat(result)
                .isEqualTo("{\"episodeSummary\":\"ok\"}");
        assertThat(requestCount.get()).isEqualTo(2);
        assertThat(requestBodies).hasSize(2);

        JsonNode first = requestBodies.get(0);
        assertThat(first.path("input").get(0).path("type").asText())
                .isEqualTo("video");
        assertThat(first.path("input").get(0).path("processing").asText())
                .isEqualTo("agentic");
        assertThat(first.has("system_instruction")).isTrue();
        assertThat(first.has("response_format")).isTrue();
        assertThat(first.path("response_format").has("schema"))
                .isTrue();

        JsonNode second = requestBodies.get(1);
        assertThat(second.has("system_instruction")).isFalse();
        assertThat(second.has("response_format")).isFalse();
        assertThat(second.has("store")).isFalse();
        assertThat(second.path("input").size()).isEqualTo(2);
        assertThat(second.path("input").get(0).path("type").asText())
                .isEqualTo("video");
        assertThat(second.path("input").get(0).path("processing").asText())
                .isEqualTo("agentic");
        assertThat(second.path("input").get(1).path("type").asText())
                .isEqualTo("text");
        assertThat(second.path("input").get(1).path("text").asText())
                .contains("SYSTEM INSTRUCTIONS")
                .contains("Analyze the episode")
                .contains("Return ONLY one valid JSON object")
                .contains("episodeSummary")
                .contains("Use the video-processing tools selectively");
    }

    @Test
    void agenticVideoRetriesOnceWithGeminiToolCallErrorInPrompt()
            throws Exception {

        ObjectMapper objectMapper = new ObjectMapper();
        AtomicInteger requestCount = new AtomicInteger();
        List<JsonNode> requestBodies = new ArrayList<>();

        server = HttpServer.create(
                new InetSocketAddress("127.0.0.1", 0),
                0
        );
        server.createContext(
                "/interactions",
                exchange -> {
                    byte[] requestBytes = exchange.getRequestBody().readAllBytes();
                    requestBodies.add(objectMapper.readTree(requestBytes));

                    int count = requestCount.incrementAndGet();

                    if (count == 1) {
                        writeJson(
                                exchange,
                                400,
                                invalidRequestError()
                        );
                        return;
                    }

                    if (count == 2) {
                        writeJson(
                                exchange,
                                400,
                                tooManyToolCallsError()
                        );
                        return;
                    }

                    writeJson(
                            exchange,
                            200,
                            successResponse(
                                    "{\"episodeSummary\":\"recovered\"}"
                            )
                    );
                }
        );
        server.start();

        GeminiAiClient client = client(
                objectMapper,
                server.getAddress().getPort()
        );

        String result = client.generate(request());

        assertThat(result)
                .isEqualTo("{\"episodeSummary\":\"recovered\"}");
        assertThat(requestCount.get()).isEqualTo(3);
        assertThat(requestBodies).hasSize(3);

        JsonNode second = requestBodies.get(1);
        JsonNode third = requestBodies.get(2);

        assertThat(second.has("response_format")).isFalse();
        assertThat(third.has("response_format")).isFalse();

        String normalPrompt =
                second.path("input").get(1).path("text").asText();
        String recoveryPrompt =
                third.path("input").get(1).path("text").asText();

        assertThat(normalPrompt)
                .doesNotContain("PREVIOUS GEMINI ERROR");

        assertThat(recoveryPrompt)
                .contains("PREVIOUS GEMINI ERROR")
                .contains("Model generated too many tool calls")
                .contains("This is the retry requested by that error")
                .contains("using fewer internal video-processing/tool calls")
                .contains("Do not repeat an exhaustive navigation strategy");
    }

    @Test
    void agenticVideoRepairsCommonJsonSyntaxLocallyWithoutAnotherApiCall()
            throws Exception {

        ObjectMapper objectMapper = new ObjectMapper();
        AtomicInteger requestCount = new AtomicInteger();

        server = HttpServer.create(
                new InetSocketAddress("127.0.0.1", 0),
                0
        );
        server.createContext(
                "/interactions",
                exchange -> {
                    int count = requestCount.incrementAndGet();

                    if (count == 1) {
                        writeJson(
                                exchange,
                                400,
                                invalidRequestError()
                        );
                        return;
                    }

                    writeJson(
                            exchange,
                            200,
                            successResponse(
                                    """
                                    {
                                      "episodeSummary": "ok",
                                      hookPotential: 0.91,
                                    }
                                    """
                            )
                    );
                }
        );
        server.start();

        GeminiAiClient client = client(
                objectMapper,
                server.getAddress().getPort()
        );

        String result = client.generate(request());
        JsonNode parsed = objectMapper.readTree(result);

        assertThat(requestCount.get()).isEqualTo(2);
        assertThat(parsed.path("episodeSummary").asText())
                .isEqualTo("ok");
        assertThat(parsed.path("hookPotential").asDouble())
                .isEqualTo(0.91);
    }

    @Test
    void agenticVideoUsesTextOnlyStructuredRepairWhenLocalJsonRepairCannotParse()
            throws Exception {

        ObjectMapper objectMapper = new ObjectMapper();
        AtomicInteger requestCount = new AtomicInteger();
        List<JsonNode> requestBodies = new ArrayList<>();

        server = HttpServer.create(
                new InetSocketAddress("127.0.0.1", 0),
                0
        );
        server.createContext(
                "/interactions",
                exchange -> {
                    byte[] requestBytes = exchange.getRequestBody().readAllBytes();
                    requestBodies.add(objectMapper.readTree(requestBytes));

                    int count = requestCount.incrementAndGet();

                    if (count == 1) {
                        writeJson(
                                exchange,
                                400,
                                invalidRequestError()
                        );
                        return;
                    }

                    if (count == 2) {
                        writeJson(
                                exchange,
                                200,
                                successResponse(
                                        "{\"episodeSummary\":\"ok\" \"broken\":true}"
                                )
                        );
                        return;
                    }

                    writeJson(
                            exchange,
                            200,
                            successResponse(
                                    "{\"episodeSummary\":\"ok\"}"
                            )
                    );
                }
        );
        server.start();

        GeminiAiClient client = client(
                objectMapper,
                server.getAddress().getPort()
        );

        String result = client.generate(request());

        assertThat(result)
                .isEqualTo("{\"episodeSummary\":\"ok\"}");
        assertThat(requestCount.get()).isEqualTo(3);

        JsonNode repairRequest = requestBodies.get(2);
        assertThat(repairRequest.path("input").isTextual()).isTrue();
        assertThat(repairRequest.path("input").asText())
                .contains("MALFORMED JSON")
                .contains("Do not re-analyze the source video");
        assertThat(repairRequest.has("response_format")).isTrue();
        assertThat(repairRequest.path("response_format").has("schema"))
                .isTrue();
        assertThat(repairRequest.toString())
                .doesNotContain("test-file")
                .doesNotContain("\"type\":\"video\"");
    }

    private GeminiAiClient client(
            ObjectMapper objectMapper,
            int port
    ) {
        return new GeminiAiClient(
                new AiProperties(
                        "test-key",
                        "http://127.0.0.1:" + port,
                        "gemini-3.5-flash-lite"
                ),
                objectMapper,
                new AiRequestLimiter()
        );
    }

    private AiGenerationRequest request() {
        Map<String, Object> responseSchema = Map.of(
                "type", "object",
                "properties", Map.of(
                        "episodeSummary", Map.of(
                                "type", "string"
                        )
                ),
                "required", List.of("episodeSummary")
        );

        return new AiGenerationRequest(
                "You are the episode intelligence system.",
                "Analyze the episode",
                responseSchema,
                List.of(),
                List.of(
                        new AiVideoInput(
                                "https://generativelanguage.googleapis.com/v1beta/files/test-file",
                                "video/mp4",
                                "agentic"
                        )
                )
        );
    }

    private String invalidRequestError() {
        return """
                {
                  "error": {
                    "message": "Request contains an invalid argument.",
                    "code": "invalid_request"
                  }
                }
                """;
    }

    private String tooManyToolCallsError() {
        return """
                {
                  "error": {
                    "message": "Model generated too many tool calls. Please retry the request. If the issue persists, include this error message in the retry prompt to allow the model to call a valid number of tools.",
                    "code": "Model generated function call(s)."
                  }
                }
                """;
    }

    private String successResponse(
            String outputText
    ) throws IOException {
        ObjectMapper objectMapper = new ObjectMapper();
        return objectMapper.writeValueAsString(
                Map.of(
                        "steps", List.of(
                                Map.of(
                                        "type", "model_output",
                                        "content", List.of(
                                                Map.of(
                                                        "type", "text",
                                                        "text", outputText
                                                )
                                        )
                                )
                        )
                )
        );
    }

    private void writeJson(
            HttpExchange exchange,
            int status,
            String body
    ) throws IOException {
        byte[] bytes = body.getBytes(StandardCharsets.UTF_8);
        exchange.getResponseHeaders().set(
                "Content-Type",
                "application/json"
        );
        exchange.sendResponseHeaders(
                status,
                bytes.length
        );
        exchange.getResponseBody().write(bytes);
        exchange.close();
    }
}
