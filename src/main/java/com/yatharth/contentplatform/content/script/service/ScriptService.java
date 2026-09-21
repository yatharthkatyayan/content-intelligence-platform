package com.yatharth.contentplatform.content.script.service;

import com.yatharth.contentplatform.content.idea.entity.ContentIdea;
import com.yatharth.contentplatform.content.idea.entity.IdeaStatus;
import com.yatharth.contentplatform.content.idea.repository.ContentIdeaRepository;
import com.yatharth.contentplatform.content.script.dto.ScriptResponse;
import com.yatharth.contentplatform.content.script.entity.Script;
import com.yatharth.contentplatform.content.script.entity.ScriptStatus;
import com.yatharth.contentplatform.content.script.generation.AIScript;
import com.yatharth.contentplatform.content.script.generation.ScriptGenerationEngine;
import com.yatharth.contentplatform.content.script.generation.ScriptGenerationResult;
import com.yatharth.contentplatform.content.script.repository.ScriptRepository;
import com.yatharth.contentplatform.exception.InvalidOperationException;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import com.yatharth.contentplatform.source.segmentation.SourceSegmentationService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.Optional;

@Service
@RequiredArgsConstructor
public class ScriptService {

    private final ScriptRepository scriptRepository;
    private final ContentIdeaRepository contentIdeaRepository;
    private final ScriptGenerationEngine scriptGenerationEngine;
    private final SourceSegmentationService sourceSegmentationService;

    @Transactional
    public ScriptResponse generateScript(Long ideaId) {

        Script script = generateScriptEntity(ideaId);

        return ScriptResponse.from(script);
    }

    @Transactional(readOnly = true)
    public List<ScriptResponse> getScriptsByIdea(Long ideaId) {

        if (!contentIdeaRepository.existsById(ideaId)) {
            throw new ResourceNotFoundException(
                    "Content idea not found with id: " + ideaId
            );
        }

        return scriptRepository
                .findByIdeaIdOrderByCreatedAtDesc(ideaId)
                .stream()
                .map(ScriptResponse::from)
                .toList();
    }

    @Transactional(readOnly = true)
    public ScriptResponse getScript(Long scriptId) {

        Script script = scriptRepository.findById(scriptId)
                .orElseThrow(() ->
                        new ResourceNotFoundException(
                                "Script not found with id: " + scriptId
                        )
                );

        return ScriptResponse.from(script);
    }

    @Transactional
    public Script generateScriptEntity(Long ideaId) {

        ContentIdea idea =
                contentIdeaRepository.findById(ideaId)
                        .orElseThrow(() ->
                                new ResourceNotFoundException(
                                        "Content idea not found with id: "
                                                + ideaId
                                )
                        );

        if (idea.getStatus() != IdeaStatus.SELECTED) {
            throw new InvalidOperationException(
                    "A script can only be generated for a selected content idea"
            );
        }

        Optional<Script> existingScript =
                scriptRepository
                        .findFirstByIdeaIdOrderByCreatedAtDesc(
                                ideaId
                        );

        if (existingScript.isPresent()) {
            return existingScript.get();
        }

        SourceContent sourceContent =
                idea.getCandidate()
                        .getSourceContent();

        Long sourceContentId =
                sourceContent.getId();

        List<SourceSegment> sourceSegments =
                sourceSegmentationService.segment(
                        sourceContentId
                );

        if (sourceSegments.isEmpty()) {
            throw new InvalidOperationException(
                    "No source segments available for source-grounded " +
                            "script generation. sourceContentId="
                            + sourceContentId
            );
        }

        ScriptGenerationResult generationResult =
                scriptGenerationEngine.generate(
                        idea,
                        sourceContent,
                        sourceSegments
                );

        AIScript generatedScript =
                generationResult.script();

        Script script = new Script();

        script.setIdea(idea);
        script.setTitle(generatedScript.title());
        script.setHook(generatedScript.hook());
        script.setBody(generatedScript.body());
        script.setCallToAction(
                generatedScript.callToAction()
        );
        script.setEstimatedDurationSeconds(
                generatedScript.estimatedDurationSeconds()
        );
        script.setStatus(ScriptStatus.GENERATED);

        return scriptRepository.save(script);
    }

    @Transactional(readOnly = true)
    public Long getSourceContentId(Long scriptId) {

        Script script =
                scriptRepository.findById(scriptId)
                        .orElseThrow(() ->
                                new ResourceNotFoundException(
                                        "Script not found with id: "
                                                + scriptId
                                )
                        );

        return script.getIdea()
                .getCandidate()
                .getSourceContent()
                .getId();
    }
}