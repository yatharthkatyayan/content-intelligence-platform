package com.yatharth.contentplatform.content.video.service;

import com.yatharth.contentplatform.content.script.entity.Script;
import com.yatharth.contentplatform.content.script.repository.ScriptRepository;
import com.yatharth.contentplatform.content.video.assembly.VideoAssemblyEngine;
import com.yatharth.contentplatform.content.video.entity.Video;
import com.yatharth.contentplatform.content.video.repository.VideoRepository;
import com.yatharth.contentplatform.exception.ResourceNotFoundException;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@RequiredArgsConstructor
public class VideoService {

    private final VideoRepository videoRepository;
    private final ScriptRepository scriptRepository;

    @Transactional
    public Video saveAssembledVideo(
            Long scriptId,
            String filePath,
            int durationSeconds
    ) {

        Script script =
                scriptRepository.findById(scriptId)
                        .orElseThrow(() ->
                                new ResourceNotFoundException(
                                        "Script not found: " + scriptId
                                )
                        );

        Video existingVideo =
                videoRepository.findByIdeaId(
                        script.getIdea().getId()
                ).orElse(null);

        if (existingVideo != null) {
            return existingVideo;
        }

        Video video = new Video();

        video.setIdea(script.getIdea());
        video.setTitle(script.getTitle());
        video.setFilePath(filePath);
        video.setDurationSeconds(durationSeconds);
        video.setStatus(
                com.yatharth.contentplatform.content.video.entity.VideoStatus.ASSEMBLED
        );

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