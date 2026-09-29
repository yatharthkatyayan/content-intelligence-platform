package com.yatharth.contentplatform.source.anime.intelligence;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.yatharth.contentplatform.ai.AiClient;
import com.yatharth.contentplatform.ai.AiGenerationRequest;
import com.yatharth.contentplatform.ai.config.AiProperties;
import com.yatharth.contentplatform.source.entity.SourceContent;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.ArgumentCaptor;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import java.util.List;
import java.util.Optional;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

@ExtendWith(MockitoExtension.class)
class AnimeEpisodeIntelligenceServiceTests {

    @Mock
    private AnimeEpisodeIntelligenceRepository repository;

    @Mock
    private AiClient aiClient;

    private final ObjectMapper objectMapper = new ObjectMapper();

    @Test
    void analyzeUsesCachedIntelligenceForMatchingSourceFingerprintVersionAndModel()
            throws Exception {
        SourceContent sourceContent = sourceContent();
        AnimeEpisodeIntelligenceResult result = result();

        AnimeEpisodeIntelligence cached = new AnimeEpisodeIntelligence();
        cached.setSourceContentId(86L);
        cached.setSourceFingerprint("fingerprint-1");
        cached.setAnalysisVersion("anime-episode-intelligence-v1");
        cached.setModel("gemini-3.5-flash-lite");
        cached.setProcessingMode("agentic");
        cached.setEpisodeDurationSeconds(1400.0);
        cached.setCandidateCount(1);
        cached.setProtectedMomentCount(1);
        cached.setIntelligenceJson(objectMapper.writeValueAsString(result));

        when(repository.findBySourceContentIdAndSourceFingerprintAndAnalysisVersionAndModel(
                86L,
                "fingerprint-1",
                "anime-episode-intelligence-v1",
                "gemini-3.5-flash-lite"
        )).thenReturn(Optional.of(cached));

        AnimeEpisodeIntelligenceService service = service();

        AnimeEpisodeIntelligenceResult actual = service.analyze(
                sourceContent,
                "fingerprint-1",
                1400.0,
                "https://generativelanguage.googleapis.com/v1beta/files/example",
                "video/mp4"
        );

        assertThat(actual).isEqualTo(result);
        verify(aiClient, never()).generate(any());
        verify(repository, never()).saveAndFlush(any());
    }

    @Test
    void analyzeSendsOneAgenticFullVideoRequestAndPersistsStructuredResult()
            throws Exception {
        SourceContent sourceContent = sourceContent();
        AnimeEpisodeIntelligenceResult result = result();
        String response = objectMapper.writeValueAsString(result);

        when(repository.findBySourceContentIdAndSourceFingerprintAndAnalysisVersionAndModel(
                86L,
                "fingerprint-1",
                "anime-episode-intelligence-v1",
                "gemini-3.5-flash-lite"
        )).thenReturn(Optional.empty());
        when(aiClient.generate(any())).thenReturn(response);

        AnimeEpisodeIntelligenceService service = service();

        AnimeEpisodeIntelligenceResult actual = service.analyze(
                sourceContent,
                "fingerprint-1",
                1400.0,
                "https://generativelanguage.googleapis.com/v1beta/files/example",
                "video/mp4"
        );

        assertThat(actual).isEqualTo(result);

        ArgumentCaptor<AiGenerationRequest> requestCaptor =
                ArgumentCaptor.forClass(AiGenerationRequest.class);
        verify(aiClient).generate(requestCaptor.capture());

        AiGenerationRequest request = requestCaptor.getValue();
        assertThat(request.imageInputs()).isEmpty();
        assertThat(request.videoInputs()).hasSize(1);
        assertThat(request.videoInputs().getFirst().uri())
                .isEqualTo("https://generativelanguage.googleapis.com/v1beta/files/example");
        assertThat(request.videoInputs().getFirst().mimeType())
                .isEqualTo("video/mp4");
        assertThat(request.videoInputs().getFirst().processing())
                .isEqualTo("agentic");

        ArgumentCaptor<AnimeEpisodeIntelligence> entityCaptor =
                ArgumentCaptor.forClass(AnimeEpisodeIntelligence.class);
        verify(repository).saveAndFlush(entityCaptor.capture());

        AnimeEpisodeIntelligence entity = entityCaptor.getValue();
        assertThat(entity.getSourceContentId()).isEqualTo(86L);
        assertThat(entity.getSourceFingerprint()).isEqualTo("fingerprint-1");
        assertThat(entity.getAnalysisVersion()).isEqualTo("anime-episode-intelligence-v1");
        assertThat(entity.getModel()).isEqualTo("gemini-3.5-flash-lite");
        assertThat(entity.getProcessingMode()).isEqualTo("agentic");
        assertThat(entity.getEpisodeDurationSeconds()).isEqualTo(1400.0);
        assertThat(entity.getCandidateCount()).isEqualTo(1);
        assertThat(entity.getProtectedMomentCount()).isEqualTo(1);
        assertThat(entity.getIntelligenceJson()).contains("Nozarashi");
    }


    @Test
    void importExternalPersistsGptIntelligenceWithoutCallingAiClient()
            throws Exception {
        SourceContent sourceContent = sourceContent();
        AnimeEpisodeIntelligenceResult result = result();

        when(repository.findBySourceContentIdAndSourceFingerprintAndAnalysisVersionAndModel(
                86L,
                "fingerprint-1",
                "anime-episode-intelligence-v1",
                "gpt-5.6-sol"
        )).thenReturn(Optional.empty());

        AnimeEpisodeIntelligenceResult actual = externalService().importExternal(
                sourceContent,
                "fingerprint-1",
                1400.0,
                result
        );

        assertThat(actual).isEqualTo(result);
        verify(aiClient, never()).generate(any());

        ArgumentCaptor<AnimeEpisodeIntelligence> entityCaptor =
                ArgumentCaptor.forClass(AnimeEpisodeIntelligence.class);
        verify(repository).saveAndFlush(entityCaptor.capture());

        AnimeEpisodeIntelligence entity = entityCaptor.getValue();
        assertThat(entity.getSourceContentId()).isEqualTo(86L);
        assertThat(entity.getSourceFingerprint()).isEqualTo("fingerprint-1");
        assertThat(entity.getAnalysisVersion()).isEqualTo("anime-episode-intelligence-v1");
        assertThat(entity.getModel()).isEqualTo("gpt-5.6-sol");
        assertThat(entity.getProcessingMode()).isEqualTo("external-editorial");
        assertThat(entity.getCandidateCount()).isEqualTo(1);
        assertThat(entity.getProtectedMomentCount()).isEqualTo(1);
        assertThat(entity.getIntelligenceJson()).contains("Nozarashi");
    }

    @Test
    void analyzeExpandsCandidateRangeToContainValidAiSelectedAnchors()
            throws Exception {
        SourceContent sourceContent = sourceContent();

        AnimeEpisodeIntelligenceResult aiResult =
                new AnimeEpisodeIntelligenceResult(
                        "A complete episode story.",
                        List.of(
                                new AnimeEpisodeIntelligenceResult.StoryBeat(
                                        90.0,
                                        140.0,
                                        "REVEAL",
                                        "A decisive reveal changes the scene.",
                                        0.95
                                )
                        ),
                        List.of(
                                new AnimeEpisodeIntelligenceResult.CandidateStory(
                                        "Candidate with narrow container",
                                        100.0,
                                        120.0,
                                        "The candidate range is narrower than its valid anchor.",
                                        "Strong reveal payoff.",
                                        0.90,
                                        List.of(
                                                new AnimeEpisodeIntelligenceResult.SourceAnchor(
                                                        95.0,
                                                        126.0,
                                                        "REVEAL",
                                                        "Important source moment.",
                                                        true,
                                                        true
                                                )
                                        )
                                )
                        ),
                        List.of(
                                new AnimeEpisodeIntelligenceResult.ProtectedMoment(
                                        95.0,
                                        126.0,
                                        "DIALOGUE_REVEAL",
                                        "Important source moment.",
                                        true
                                )
                        )
                );

        when(repository.findBySourceContentIdAndSourceFingerprintAndAnalysisVersionAndModel(
                86L,
                "fingerprint-1",
                "anime-episode-intelligence-v1",
                "gemini-3.5-flash-lite"
        )).thenReturn(Optional.empty());
        when(aiClient.generate(any())).thenReturn(
                objectMapper.writeValueAsString(aiResult)
        );

        AnimeEpisodeIntelligenceResult actual = service().analyze(
                sourceContent,
                "fingerprint-1",
                1400.0,
                "https://generativelanguage.googleapis.com/v1beta/files/example",
                "video/mp4"
        );

        AnimeEpisodeIntelligenceResult.CandidateStory candidate =
                actual.candidateStories().getFirst();

        assertThat(candidate.startTimeSeconds()).isEqualTo(95.0);
        assertThat(candidate.endTimeSeconds()).isEqualTo(126.0);
        assertThat(candidate.sourceAnchors()).isEqualTo(
                aiResult.candidateStories().getFirst().sourceAnchors()
        );

        ArgumentCaptor<AnimeEpisodeIntelligence> entityCaptor =
                ArgumentCaptor.forClass(AnimeEpisodeIntelligence.class);
        verify(repository).saveAndFlush(entityCaptor.capture());

        AnimeEpisodeIntelligenceResult persisted = objectMapper.readValue(
                entityCaptor.getValue().getIntelligenceJson(),
                AnimeEpisodeIntelligenceResult.class
        );

        assertThat(persisted.candidateStories().getFirst().startTimeSeconds())
                .isEqualTo(95.0);
        assertThat(persisted.candidateStories().getFirst().endTimeSeconds())
                .isEqualTo(126.0);
    }

    private AnimeEpisodeIntelligenceService service() {
        return new AnimeEpisodeIntelligenceService(
                repository,
                aiClient,
                objectMapper,
                new AiProperties(
                        "test-key",
                        "https://generativelanguage.googleapis.com/v1beta",
                        "gemini-3.5-flash-lite"
                ),
                new AnimeEpisodeIntelligenceProperties(
                        "anime-episode-intelligence-v1",
                        "agentic",
                        AnimeEpisodeIntelligenceProvider.GEMINI,
                        null
                )
        );
    }

    private AnimeEpisodeIntelligenceService externalService() {
        return new AnimeEpisodeIntelligenceService(
                repository,
                aiClient,
                objectMapper,
                new AiProperties(
                        "test-key",
                        "https://generativelanguage.googleapis.com/v1beta",
                        "gemini-3.5-flash-lite"
                ),
                new AnimeEpisodeIntelligenceProperties(
                        "anime-episode-intelligence-v1",
                        "agentic",
                        AnimeEpisodeIntelligenceProvider.EXTERNAL,
                        "gpt-5.6-sol"
                )
        );
    }

    private SourceContent sourceContent() {
        SourceContent sourceContent = new SourceContent();
        sourceContent.setId(86L);
        sourceContent.setTitle("Bleach test episode");
        sourceContent.setDescription("Episode intelligence test");
        return sourceContent;
    }

    private AnimeEpisodeIntelligenceResult result() {
        return new AnimeEpisodeIntelligenceResult(
                "Zaraki reaches a decisive reveal and battle payoff.",
                List.of(
                        new AnimeEpisodeIntelligenceResult.StoryBeat(
                                100.0,
                                140.0,
                                "REVEAL",
                                "Zaraki reveals Nozarashi.",
                                0.98
                        )
                ),
                List.of(
                        new AnimeEpisodeIntelligenceResult.CandidateStory(
                                "Nozarashi Changes the Fight",
                                80.0,
                                220.0,
                                "A reveal leads into the battle payoff.",
                                "The weapon reveal changes the stakes.",
                                0.97,
                                List.of(
                                        new AnimeEpisodeIntelligenceResult.SourceAnchor(
                                                110.0,
                                                118.0,
                                                "REVEAL",
                                                "Drink, Nozarashi reveal.",
                                                true,
                                                true
                                        )
                                )
                        )
                ),
                List.of(
                        new AnimeEpisodeIntelligenceResult.ProtectedMoment(
                                110.0,
                                118.0,
                                "DIALOGUE_REVEAL",
                                "Drink, Nozarashi reveal.",
                                true
                        )
                )
        );
    }
}


