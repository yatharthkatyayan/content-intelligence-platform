package com.yatharth.contentplatform.discovery;

import com.yatharth.contentplatform.channel.entity.Channel;
import com.yatharth.contentplatform.channel.repository.ChannelRepository;
import com.yatharth.contentplatform.discovery.source.YouTubeContentSource;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import com.yatharth.contentplatform.source.entity.Source;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.entity.SourceType;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import com.yatharth.contentplatform.source.repository.SourceRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class DiscoveryService {

    private final List<ContentSource> contentSources;
    private final YouTubeContentSource youTubeContentSource;
    private final SourceRepository sourceRepository;
    private final SourceContentRepository sourceContentRepository;
    private final ApplicationEventPublisher eventPublisher;
    private final ChannelRepository channelRepository;

    @Transactional
    public List<SourceContent> discover(
            DiscoveryContext context
    ) {

        List<SourceContent> savedContent =
                new ArrayList<>();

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
                    contentSource.discover(
                            sourceContext
                    );

            for (DiscoveredContent item : discovered) {

                if (existingExternalIds.contains(
                        item.externalId()
                )) {
                    continue;
                }

                SourceContent content =
                        createSourceContent(
                                source,
                                item
                        );

                SourceContent saved =
                        sourceContentRepository.save(
                                content
                        );

                savedContent.add(saved);

                existingExternalIds.add(
                        item.externalId()
                );

                eventPublisher.publishEvent(
                        new SourceContentDiscoveredEvent(
                                saved.getId(),
                                context.niche()
                        )
                );

                if (savedContent.size()
                        >= context.limit()) {
                    break;
                }
            }

            if (savedContent.size()
                    >= context.limit()) {
                break;
            }
        }

        return savedContent;
    }

    @Transactional
    public List<SourceContent> discoverForChannel(
            Long channelId,
            Integer limit
    ) {
        Channel channel =
                channelRepository.findById(channelId)
                        .orElseThrow(() ->
                                new ResourceNotFoundException(
                                        "Channel not found: " + channelId
                                )
                        );

        if (!Boolean.TRUE.equals(channel.getEnabled())) {
            throw new IllegalStateException(
                    "Channel is disabled: " + channelId
            );
        }

        int discoveryLimit =
                limit != null
                        ? limit
                        : channel.getDailyVideoTarget();

        Set<String> targetCountries =
                channel.getTargetCountries() == null
                        ? Set.of()
                        : Set.copyOf(channel.getTargetCountries());

        DiscoveryContext context =
                new DiscoveryContext(
                        channel.getNiche(),
                        channel.getLanguage(),
                        targetCountries,
                        Instant.now().minusSeconds(24 * 60 * 60),
                        discoveryLimit,
                        Set.of()
                );

        return discover(context);
    }


    /**
     * Ingest one exact YouTube video.
     *
     * The resulting SourceContent is published through the
     * same discovery event used by normal discovery.
     */
    @Transactional
    public SourceContent discoverYouTubeUrl(
            String url,
            String niche
    ) {

        Source source =
                sourceRepository
                        .findByTypeAndEnabledTrue(
                                SourceType.YOUTUBE
                        )
                        .orElseThrow(() ->
                                new ResourceNotFoundException(
                                        "Enabled YouTube source not found"
                                )
                        );

        DiscoveredContent discovered =
                youTubeContentSource.discoverByUrl(
                        url
                );

        SourceContent existing =
                sourceContentRepository
                        .findBySourceId(source.getId())
                        .stream()
                        .filter(content ->
                                content.getExternalId()
                                        .equals(
                                                discovered.externalId()
                                        )
                        )
                        .findFirst()
                        .orElse(null);

        if (existing != null) {
            return existing;
        }

        SourceContent content =
                createSourceContent(
                        source,
                        discovered
                );

        SourceContent saved =
                sourceContentRepository.save(
                        content
                );

        eventPublisher.publishEvent(
                new SourceContentDiscoveredEvent(
                        saved.getId(),
                        niche
                )
        );

        return saved;
    }

    private SourceContent createSourceContent(
            Source source,
            DiscoveredContent item
    ) {

        SourceContent content =
                new SourceContent();

        content.setSource(source);
        content.setExternalId(
                item.externalId()
        );
        content.setTitle(
                item.title()
        );
        content.setDescription(
                item.description()
        );
        content.setUrl(
                item.url()
        );
        content.setThumbnailUrl(
                item.thumbnailUrl()
        );
        content.setAuthorName(
                item.authorName()
        );
        content.setPublishedAt(
                item.publishedAt()
        );
        content.setDurationSeconds(
                item.durationSeconds()
        );
        content.setViewCount(
                item.viewCount()
        );
        content.setLikeCount(
                item.likeCount()
        );
        content.setCommentCount(
                item.commentCount()
        );

        return content;
    }
}