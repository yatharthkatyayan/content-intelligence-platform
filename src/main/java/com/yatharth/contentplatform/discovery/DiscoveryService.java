package com.yatharth.contentplatform.discovery;

import com.yatharth.contentplatform.source.entity.Source;
import com.yatharth.contentplatform.source.entity.SourceContent;
import com.yatharth.contentplatform.source.repository.SourceContentRepository;
import com.yatharth.contentplatform.source.repository.SourceRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.ArrayList;
import java.util.List;

@Service
@RequiredArgsConstructor
public class DiscoveryService {

    private final List<ContentSource> contentSources;
    private final SourceRepository sourceRepository;
    private final SourceContentRepository sourceContentRepository;

    @Transactional
    public List<SourceContent> discover(DiscoveryContext context) {

        List<SourceContent> savedContent = new ArrayList<>();

        for (ContentSource contentSource : contentSources) {

            Source source = sourceRepository
                    .findByTypeAndEnabledTrue(
                            contentSource.getSourceType()
                    )
                    .orElseThrow(() ->
                            new IllegalStateException(
                                    "No enabled source configured for "
                                            + contentSource.getSourceType()
                            )
                    );

            List<DiscoveredContent> discovered =
                    contentSource.discover(context);

            for (DiscoveredContent item : discovered) {

                if (sourceContentRepository
                        .existsBySourceIdAndExternalId(
                                source.getId(),
                                item.externalId()
                        )) {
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

                savedContent.add(
                        sourceContentRepository.save(content)
                );
            }
        }

        return savedContent;
    }
}