package com.yatharth.contentplatform.content.video.service;

import com.yatharth.contentplatform.content.idea.entity.ContentIdea;
import com.yatharth.contentplatform.content.script.entity.Script;
import com.yatharth.contentplatform.content.script.entity.ScriptSourceSegment;
import com.yatharth.contentplatform.content.video.assembly.VideoAssemblyEngine;
import com.yatharth.contentplatform.content.video.assembly.VideoAssemblyResult;
import com.yatharth.contentplatform.content.video.entity.Video;
import com.yatharth.contentplatform.content.video.entity.VideoStatus;
import com.yatharth.contentplatform.content.video.repository.VideoRepository;
import com.yatharth.contentplatform.exception.InvalidOperationException;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

@Service
@RequiredArgsConstructor
public class VideoService {

    private final VideoRepository videoRepository;
    private final VideoAssemblyEngine videoAssemblyEngine;

    @Transactional
    public Video assemble(
            Script script,
            List<ScriptSourceSegment> selectedSegments
    ) {

        if (selectedSegments == null || selectedSegments.isEmpty()) {
            throw new InvalidOperationException(
                    "Cannot assemble video without selected source segments"
            );
        }

        Video existingVideo =
                videoRepository.findByIdeaId(script.getIdea().getId())
                        .orElse(null);

        if (existingVideo != null) {
            return existingVideo;
        }

        ContentIdea idea = script.getIdea();

        VideoAssemblyResult result =
                videoAssemblyEngine.assemble(
                        script,
                        selectedSegments
                );

        Video video = new Video();

        video.setIdea(idea);
        video.setTitle(script.getTitle());
        video.setFilePath(result.filePath());
        video.setDurationSeconds(result.durationSeconds());
        video.setStatus(VideoStatus.ASSEMBLED);

        return videoRepository.save(video);
    }

    @Transactional(readOnly = true)
    public Video getById(Long videoId) {

        return videoRepository.findById(videoId)
                .orElseThrow(() ->
                        new ResourceNotFoundException(
                                "Video not found: " + videoId
                        )
                );
    }
}