package com.yatharth.contentplatform.source.segmentation;

import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceSegment;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import com.yatharth.contentplatform.source.repository.SourceSegmentRepository;
import com.yatharth.contentplatform.source.transcript.NormalizedTranscriptSegment;
import com.yatharth.contentplatform.source.transcript.TranscriptNormalizer;
import com.yatharth.contentplatform.source.transcript.TranscriptProvider;
import com.yatharth.contentplatform.source.transcript.TranscriptSegment;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.ArrayList;
import java.util.List;

@Service
@RequiredArgsConstructor
public class SourceSegmentationService {

    private final SourceContentRepository sourceContentRepository;
    private final SourceSegmentRepository sourceSegmentRepository;
    private final SourceSegmenter textSourceSegmenter;
    private final List<TranscriptProvider> transcriptProviders;
    private final TranscriptNormalizer transcriptNormalizer;

    @Transactional
    public List<SourceSegment> segment(Long sourceContentId) {

        /*
         * Lock the source-content row so that only one transaction
         * can initialize its segments at a time.
         *
         * Different source contents can still be processed concurrently.
         */
        SourceContent sourceContent =
                sourceContentRepository
                        .findByIdForUpdate(sourceContentId)
                        .orElseThrow(() ->
                                new ResourceNotFoundException(
                                        "Source content not found with id: "
                                                + sourceContentId
                                )
                        );

        /*
         * Re-check after acquiring the lock.
         *
         * This is important because another worker may have created
         * the segments before this transaction obtained the lock.
         */
        List<SourceSegment> existingSegments =
                sourceSegmentRepository
                        .findBySourceContentIdOrderBySegmentIndexAsc(
                                sourceContentId
                        );

        if (!existingSegments.isEmpty()) {
            return existingSegments;
        }

        TranscriptProvider transcriptProvider =
                transcriptProviders.stream()
                        .filter(provider ->
                                provider.supports(sourceContent)
                        )
                        .findFirst()
                        .orElse(null);

        if (transcriptProvider != null) {

            List<TranscriptSegment> transcript =
                    transcriptProvider.getTranscript(
                            sourceContent
                    );

            List<NormalizedTranscriptSegment> normalizedTranscript =
                    transcriptNormalizer.normalize(
                            transcript
                    );

            return createTranscriptSegments(
                    sourceContent,
                    normalizedTranscript
            );
        }

        return sourceSegmentRepository.saveAll(
                textSourceSegmenter.segment(sourceContent)
        );
    }

    @Transactional(readOnly = true)
    public List<SourceSegment> getSegments(Long sourceContentId) {

        if (!sourceContentRepository.existsById(sourceContentId)) {
            throw new ResourceNotFoundException(
                    "Source content not found: " + sourceContentId
            );
        }

        return sourceSegmentRepository
                .findBySourceContentIdOrderBySegmentIndexAsc(
                        sourceContentId
                );
    }

    private List<SourceSegment> createTranscriptSegments(
            SourceContent sourceContent,
            List<NormalizedTranscriptSegment> transcript
    ) {

        if (transcript.isEmpty()) {
            return List.of();
        }

        List<SourceSegment> segments =
                new ArrayList<>(transcript.size());

        for (int i = 0; i < transcript.size(); i++) {

            NormalizedTranscriptSegment transcriptSegment =
                    transcript.get(i);

            SourceSegment segment =
                    new SourceSegment();

            segment.setSourceContent(sourceContent);

            segment.setSegmentIndex(i);

            segment.setStartTimeSeconds(
                    transcriptSegment.startTimeSeconds()
            );

            segment.setEndTimeSeconds(
                    transcriptSegment.endTimeSeconds()
            );

            segment.setText(
                    transcriptSegment.text()
            );

            segments.add(segment);
        }

        return sourceSegmentRepository.saveAll(
                segments
        );
    }
}