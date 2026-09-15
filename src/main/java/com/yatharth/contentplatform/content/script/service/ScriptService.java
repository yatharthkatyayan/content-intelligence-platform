package com.yatharth.contentplatform.content.script.service;

import com.yatharth.contentplatform.content.idea.entity.ContentIdea;
import com.yatharth.contentplatform.content.idea.repository.ContentIdeaRepository;
import com.yatharth.contentplatform.content.script.dto.ScriptResponse;
import com.yatharth.contentplatform.content.script.entity.Script;
import com.yatharth.contentplatform.content.script.generation.AIScript;
import com.yatharth.contentplatform.content.script.generation.ScriptGenerationEngine;
import com.yatharth.contentplatform.content.script.generation.ScriptGenerationResult;
import com.yatharth.contentplatform.content.script.repository.ScriptRepository;
import com.yatharth.contentplatform.exception.InvalidOperationException;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

@Service
@RequiredArgsConstructor
public class ScriptService {

    private final ScriptRepository scriptRepository;
    private final ContentIdeaRepository contentIdeaRepository;
    private final ScriptGenerationEngine scriptGenerationEngine;

    @Transactional
    public ScriptResponse generateScript(Long ideaId) {

        ContentIdea idea = contentIdeaRepository.findById(ideaId)
                .orElseThrow(() ->
                        new ResourceNotFoundException(
                                "Content idea not found with id: " + ideaId
                        )
                );

        if (idea.getStatus() != com.yatharth.contentplatform.content.idea.entity.IdeaStatus.SELECTED) {
            throw new InvalidOperationException(
                    "Script can only be generated for a selected content idea"
            );
        }

        ScriptGenerationResult result =
                scriptGenerationEngine.generate(idea);

        AIScript generatedScript = result.script();

        Script script = new Script();

        script.setIdea(idea);
        script.setTitle(generatedScript.title());
        script.setHook(generatedScript.hook());
        script.setBody(generatedScript.body());
        script.setCallToAction(generatedScript.callToAction());
        script.setEstimatedDurationSeconds(
                generatedScript.estimatedDurationSeconds()
        );

        Script savedScript = scriptRepository.save(script);

        return ScriptResponse.from(savedScript);
    }

    @Transactional(readOnly = true)
    public List<ScriptResponse> getScriptsByIdea(Long ideaId) {

        if (!contentIdeaRepository.existsById(ideaId)) {
            throw new ResourceNotFoundException(
                    "Content idea not found with id: " + ideaId
            );
        }

        return scriptRepository.findByIdeaIdOrderByCreatedAtDesc(ideaId)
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
}