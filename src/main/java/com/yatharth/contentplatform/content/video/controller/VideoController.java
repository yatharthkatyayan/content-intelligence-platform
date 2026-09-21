package com.yatharth.contentplatform.content.video.controller;

import com.yatharth.contentplatform.content.video.entity.Video;
import com.yatharth.contentplatform.content.video.service.VideoService;
import lombok.RequiredArgsConstructor;
import org.springframework.core.io.FileSystemResource;
import org.springframework.core.io.Resource;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.nio.file.Files;
import java.nio.file.Path;

@RestController
@RequestMapping("/api/v1/content/videos")
@RequiredArgsConstructor
public class VideoController {

    private final VideoService videoService;

    @GetMapping("/{videoId}/stream")
    public ResponseEntity<Resource> streamVideo(
            @PathVariable Long videoId
    ) throws java.io.IOException {

        Video video = videoService.getById(videoId);

        Path videoPath =
                Path.of(video.getFilePath())
                        .toAbsolutePath()
                        .normalize();

        if (!Files.exists(videoPath) || !Files.isRegularFile(videoPath)) {
            return ResponseEntity.notFound().build();
        }

        Resource resource =
                new FileSystemResource(videoPath);

        return ResponseEntity.ok()
                .contentType(
                        MediaType.parseMediaType("video/mp4")
                )
                .contentLength(resource.contentLength())
                .body(resource);
    }
}