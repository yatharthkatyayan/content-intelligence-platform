package com.yatharth.contentplatform.content.script.selection;

import com.yatharth.contentplatform.content.idea.entity.ContentIdea;
import com.yatharth.contentplatform.content.script.entity.Script;
import com.yatharth.contentplatform.content.script.entity.ScriptSourceSegment;
import com.yatharth.contentplatform.content.script.entity.ScriptStatus;
import com.yatharth.contentplatform.content.script.repository.ScriptRepository;
import com.yatharth.contentplatform.content.script.repository.ScriptSourceSegmentRepository;
import com.yatharth.contentplatform.exception.InvalidOperationException;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import com.yatharth.contentplatform.source.repository.SourceSegmentRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.*;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class SegmentSelectionService {

    private final ScriptRepository scriptRepository;
    private final SourceSegmentRepository sourceSegmentRepository;
    private final ScriptSourceSegmentRepository scriptSourceSegmentRepository;
    private final SegmentSelectionEngine segmentSelectionEngine;
    private final SegmentRelevanceScorer segmentRelevanceScorer;

    @Transactional
    public List<ScriptSourceSegment> selectSegments(
            Long scriptId
    ) {

        Script script = scriptRepository.findById(scriptId)
                .orElseThrow(() ->
                        new ResourceNotFoundException(
                                "Script not found with id: " + scriptId
                        )
                );

        List<ScriptSourceSegment> existingSelections =
                scriptSourceSegmentRepository
                        .findByScriptIdOrderBySelectionOrderAsc(
                                scriptId
                        );

        if (!existingSelections.isEmpty()) {
            return existingSelections;
        }

        if (script.getStatus() != ScriptStatus.GENERATED) {
            throw new InvalidOperationException(
                    "Source segments can only be selected for a generated script"
            );
        }


        ContentIdea idea = script.getIdea();

        if (idea == null || idea.getCandidate() == null) {
            throw new InvalidOperationException(
                    "Script is not associated with a valid content candidate"
            );
        }

        Long sourceContentId =
                idea.getCandidate()
                        .getSourceContent()
                        .getId();

        List<SourceSegment> sourceSegments =
                sourceSegmentRepository
                        .findBySourceContentIdOrderBySegmentIndexAsc(
                                sourceContentId
                        );

        if (sourceSegments.isEmpty()) {
            throw new InvalidOperationException(
                    "No source segments found for the script's source content"
            );
        }

        List<SourceSegment> candidateSegments =
                segmentRelevanceScorer.selectCandidates(
                        script,
                        sourceSegments
                );

        SegmentSelectionResult result =
                segmentSelectionEngine.select(
                        script,
                        candidateSegments
                );

        List<SelectedSegment> validatedSelections =
                validateSelections(
                        result.segments(),
                        candidateSegments
                );

        if (result.segments().isEmpty()) {
            throw new InvalidOperationException(
                    "AI did not select any source segments"
            );
        }

        Map<Long, SourceSegment> segmentsById =
                new HashMap<>();

        for (SourceSegment sourceSegment : sourceSegments) {
            segmentsById.put(
                    sourceSegment.getId(),
                    sourceSegment
            );
        }

        List<SelectedSegment> orderedSelections =
                validatedSelections
                        .stream()
                        .sorted(
                                Comparator.comparingInt(
                                        selectedSegment ->
                                                segmentsById
                                                        .get(
                                                                selectedSegment.sourceSegmentId()
                                                        )
                                                        .getSegmentIndex()
                                )
                        )
                        .toList();

        List<ScriptSourceSegment> selections =
                new ArrayList<>();

        for (int i = 0; i < orderedSelections.size(); i++) {

            SelectedSegment selectedSegment =
                    orderedSelections.get(i);

            SourceSegment sourceSegment =
                    segmentsById.get(
                            selectedSegment.sourceSegmentId()
                    );

            ScriptSourceSegment selection =
                    new ScriptSourceSegment();

            selection.setScript(script);
            selection.setSourceSegment(sourceSegment);
            selection.setSelectionOrder(i);
            selection.setRelevanceScore(
                    selectedSegment.relevanceScore()
            );

            selections.add(selection);
        }

        List<ScriptSourceSegment> savedSelections =
                scriptSourceSegmentRepository.saveAll(
                        selections
                );

        script.setStatus(ScriptStatus.SELECTED);
        scriptRepository.save(script);

        return savedSelections;
    }

    @Transactional(readOnly = true)
    public List<ScriptSourceSegment> getSelectedSegments(
            Long scriptId
    ) {
        if (!scriptRepository.existsById(scriptId)) {
            throw new ResourceNotFoundException(
                    "Script not found with id: " + scriptId
            );
        }

        return scriptSourceSegmentRepository
                .findByScriptIdOrderBySelectionOrderAsc(scriptId);
    }

    private List<SelectedSegment> validateSelections(
            List<SelectedSegment> selectedSegments,
            List<SourceSegment> availableSegments
    ) {
        if (selectedSegments == null || selectedSegments.isEmpty()) {
            throw new InvalidOperationException(
                    "AI did not select any source segments"
            );
        }

        if (selectedSegments.size() > 10) {
            throw new InvalidOperationException(
                    "AI selected too many source segments: "
                            + selectedSegments.size()
            );
        }


        Set<Long> availableSegmentIds =
                availableSegments.stream()
                        .map(SourceSegment::getId)
                        .collect(Collectors.toSet());

        Set<Long> selectedSegmentIds =
                new HashSet<>();

        for (SelectedSegment selectedSegment : selectedSegments) {

            if (selectedSegment.sourceSegmentId() == null) {
                throw new InvalidOperationException(
                        "AI returned a source segment with no ID"
                );
            }

            if (!availableSegmentIds.contains(
                    selectedSegment.sourceSegmentId()
            )) {
                throw new InvalidOperationException(
                        "AI selected an invalid source segment id: "
                                + selectedSegment.sourceSegmentId()
                );
            }

            if (!selectedSegmentIds.add(
                    selectedSegment.sourceSegmentId()
            )) {
                throw new InvalidOperationException(
                        "AI selected the same source segment more than once: "
                                + selectedSegment.sourceSegmentId()
                );
            }

            if (selectedSegment.relevanceScore() == null ||
                    selectedSegment.relevanceScore() < 0 ||
                    selectedSegment.relevanceScore() > 100) {

                throw new InvalidOperationException(
                        "AI returned an invalid relevance score for source segment: "
                                + selectedSegment.sourceSegmentId()
                );
            }
        }

        return selectedSegments;
    }

}