package com.yatharth.contentplatform.content.video.media;

import com.yatharth.contentplatform.content.script.entity.ScriptSourceSegment;
import com.yatharth.contentplatform.content.script.repository.ScriptSourceSegmentRepository;
import com.yatharth.contentplatform.exception.InvalidOperationException;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

@Service
@RequiredArgsConstructor
public class MediaAssemblyDataService {

    private final ScriptSourceSegmentRepository scriptSourceSegmentRepository;

    @Transactional(readOnly = true)
    public MediaAssemblyRequest load(
            Long scriptId
    ) {

        List<ScriptSourceSegment> selectedSegments =
                scriptSourceSegmentRepository
                        .findSelectedSegmentsWithSourceContent(
                                scriptId
                        );

        if (selectedSegments.isEmpty()) {
            throw new InvalidOperationException(
                    "No selected source segments found for script: "
                            + scriptId
            );
        }

        String sourceUrl =
                selectedSegments
                        .getFirst()
                        .getSourceSegment()
                        .getSourceContent()
                        .getUrl();

        List<MediaWorkerSegment> mediaSegments =
                selectedSegments.stream()
                        .map(segment ->
                                new MediaWorkerSegment(
                                        segment.getSourceSegment()
                                                .getStartTimeSeconds(),
                                        segment.getSourceSegment()
                                                .getEndTimeSeconds()
                                )
                        )
                        .toList();

        return new MediaAssemblyRequest(
                sourceUrl,
                mediaSegments,
                scriptId
        );
    }
}