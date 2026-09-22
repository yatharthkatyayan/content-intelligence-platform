package com.yatharth.contentplatform.source.controller;

import com.yatharth.contentplatform.content.moment.CandidateMomentFinder;
import com.yatharth.contentplatform.content.moment.CandidateMomentResult;
import com.yatharth.contentplatform.content.moment.creative.CreativeDirector;
import com.yatharth.contentplatform.content.moment.creative.CreativePlan;
import com.yatharth.contentplatform.content.moment.script.StoryScript;
import com.yatharth.contentplatform.content.moment.script.StoryScriptWriter;
import com.yatharth.contentplatform.content.moment.strategy.MomentStoryStrategist;
import com.yatharth.contentplatform.content.moment.strategy.MomentStoryStrategy;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.dto.SourceSegmentResponse;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import com.yatharth.contentplatform.source.segmentation.SourceSegmentationService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.Comparator;
import java.util.List;

@RestController
@RequestMapping("/api/v1/source-content")
@RequiredArgsConstructor
public class SourceSegmentController {

    private final SourceSegmentationService sourceSegmentationService;
    private final SourceContentRepository sourceContentRepository;
    private final CandidateMomentFinder candidateMomentFinder;
    private final MomentStoryStrategist momentStoryStrategist;
    private final StoryScriptWriter storyScriptWriter;
    private final CreativeDirector creativeDirector;

    @PostMapping("/{sourceContentId}/segments")
    public ResponseEntity<List<SourceSegmentResponse>> segmentSource(
            @PathVariable Long sourceContentId
    ) {

        List<SourceSegment> segments =
                sourceSegmentationService.segment(sourceContentId);

        return ResponseEntity
                .status(HttpStatus.CREATED)
                .body(
                        segments.stream()
                                .map(SourceSegmentResponse::from)
                                .toList()
                );
    }

    @GetMapping("/{sourceContentId}/segments")
    public List<SourceSegmentResponse> getSegments(
            @PathVariable Long sourceContentId
    ) {

        return sourceSegmentationService
                .getSegments(sourceContentId)
                .stream()
                .map(SourceSegmentResponse::from)
                .toList();
    }

    @PostMapping("/{sourceContentId}/candidate-moments")
    public CandidateMomentResult findCandidateMoments(
            @PathVariable Long sourceContentId
    ) {

        SourceContent sourceContent =
                sourceContentRepository
                        .findById(sourceContentId)
                        .orElseThrow(
                                () -> new ResourceNotFoundException(
                                        "Source content not found with id: "
                                                + sourceContentId
                                )
                        );

        List<SourceSegment> sourceSegments =
                sourceSegmentationService.segment(
                        sourceContentId
                );

        return candidateMomentFinder.find(
                sourceContent,
                sourceSegments
        );
    }

    @PostMapping("/{sourceContentId}/story-strategy")
    public MomentStoryStrategy createStoryStrategy(
            @PathVariable Long sourceContentId
    ) {

        SourceContent sourceContent =
                sourceContentRepository
                        .findById(sourceContentId)
                        .orElseThrow(
                                () -> new ResourceNotFoundException(
                                        "Source content not found with id: "
                                                + sourceContentId
                                )
                        );

        List<SourceSegment> sourceSegments =
                sourceSegmentationService.segment(
                        sourceContentId
                );

        CandidateMomentResult candidateResult =
                candidateMomentFinder.find(
                        sourceContent,
                        sourceSegments
                );

        return momentStoryStrategist.strategize(
                sourceContent,
                sourceSegments,
                candidateResult.candidates()
        );
    }

    @PostMapping("/{sourceContentId}/story-script")
    public StoryScript createStoryScript(
            @PathVariable Long sourceContentId
    ) {

        SourceContent sourceContent =
                sourceContentRepository
                        .findById(sourceContentId)
                        .orElseThrow(
                                () -> new ResourceNotFoundException(
                                        "Source content not found with id: "
                                                + sourceContentId
                                )
                        );

        List<SourceSegment> sourceSegments =
                sourceSegmentationService.segment(
                        sourceContentId
                );

        CandidateMomentResult candidateResult =
                candidateMomentFinder.find(
                        sourceContent,
                        sourceSegments
                );

        MomentStoryStrategy strategy =
                momentStoryStrategist.strategize(
                        sourceContent,
                        sourceSegments,
                        candidateResult.candidates()
                );

        List<SourceSegment> selectedSegments =
                sourceSegments.stream()
                        .filter(segment ->
                                strategy.selectedSegmentIds()
                                        .contains(segment.getId())
                        )
                        .sorted(
                                Comparator.comparing(
                                        SourceSegment::getSegmentIndex
                                )
                        )
                        .toList();

        return storyScriptWriter.write(
                sourceContent,
                selectedSegments,
                strategy
        );
    }

    @PostMapping("/{sourceContentId}/creative-plan")
    public CreativePlan createCreativePlan(
            @PathVariable Long sourceContentId
    ) {

        SourceContent sourceContent =
                sourceContentRepository
                        .findById(sourceContentId)
                        .orElseThrow(
                                () -> new ResourceNotFoundException(
                                        "Source content not found with id: "
                                                + sourceContentId
                                )
                        );

        List<SourceSegment> sourceSegments =
                sourceSegmentationService.segment(
                        sourceContentId
                );

        CandidateMomentResult candidateResult =
                candidateMomentFinder.find(
                        sourceContent,
                        sourceSegments
                );

        MomentStoryStrategy strategy =
                momentStoryStrategist.strategize(
                        sourceContent,
                        sourceSegments,
                        candidateResult.candidates()
                );

        List<SourceSegment> selectedSegments =
                sourceSegments.stream()
                        .filter(segment ->
                                strategy.selectedSegmentIds()
                                        .contains(segment.getId())
                        )
                        .sorted(
                                Comparator.comparing(
                                        SourceSegment::getSegmentIndex
                                )
                        )
                        .toList();

        StoryScript script =
                storyScriptWriter.write(
                        sourceContent,
                        selectedSegments,
                        strategy
                );

        return creativeDirector.direct(
                sourceContent,
                selectedSegments,
                strategy,
                script
        );
    }
}