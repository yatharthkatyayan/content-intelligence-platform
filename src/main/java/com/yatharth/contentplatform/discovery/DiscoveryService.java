package com.yatharth.contentplatform.discovery;

import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.entity.Source;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import com.yatharth.contentplatform.source.repository.SourceRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class DiscoveryService {

    private final List<ContentSource> contentSources;
    private final SourceRepository sourceRepository;
    private final SourceContentRepository sourceContentRepository;
    private final ApplicationEventPublisher eventPublisher;

    @Transactional
    public List<SourceContent> discover(DiscoveryContext context) {

        List<SourceContent> savedContent = new ArrayList<>();

        for (ContentSource contentSource : contentSources) {

            Source source =
                    sourceRepository
                            .findByTypeAndEnabledTrue(
                                    contentSource.getSourceType()
                            )
                            .orElseThrow(() ->
                                    new ResourceNotFoundException(
                                            "Enabled source not found: "
                                                    + contentSource.getSourceType()
                                    )
                            );

            Set<String> existingExternalIds =
                    sourceContentRepository
                            .findBySourceId(source.getId())
                            .stream()
                            .map(SourceContent::getExternalId)
                            .collect(Collectors.toSet());

            DiscoveryContext sourceContext =
                    new DiscoveryContext(
                            context.niche(),
                            context.language(),
                            context.targetCountries(),
                            context.publishedAfter(),
                            context.limit(),
                            existingExternalIds
                    );

            List<DiscoveredContent> discovered =
                    contentSource.discover(sourceContext);

            for (DiscoveredContent item : discovered) {

                if (existingExternalIds.contains(item.externalId())) {
                    continue;
                }

                SourceContent content = new SourceContent();

                content.setSource(source);
                content.setExternalId(item.externalId());
                content.setTitle(item.title());
                content.setDescription(item.description());
                content.setUrl(item.url());
                content.setThumbnailUrl(item.thumbnailUrl());
                content.setAuthorName(item.authorName());
                content.setPublishedAt(item.publishedAt());
                content.setDurationSeconds(item.durationSeconds());
                content.setViewCount(item.viewCount());
                content.setLikeCount(item.likeCount());
                content.setCommentCount(item.commentCount());

                SourceContent saved =
                        sourceContentRepository.save(content);

                savedContent.add(saved);

                existingExternalIds.add(item.externalId());

                eventPublisher.publishEvent(
                        new SourceContentDiscoveredEvent(
                                saved.getId(),
                                context.niche()
                        )
                );

                if (savedContent.size() >= context.limit()) {
                    break;
                }
            }

            if (savedContent.size() >= context.limit()) {
                break;
            }
        }

        return savedContent;
    }
}