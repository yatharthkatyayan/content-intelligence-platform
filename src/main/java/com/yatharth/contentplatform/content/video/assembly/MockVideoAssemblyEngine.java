package com.yatharth.contentplatform.content.video.assembly;

import com.yatharth.contentplatform.content.script.entity.Script;
import com.yatharth.contentplatform.content.script.entity.ScriptSourceSegment;
import org.springframework.stereotype.Component;

import java.util.List;

@Component
public class MockVideoAssemblyEngine implements VideoAssemblyEngine {

    @Override
    public VideoAssemblyResult assemble(
            Script script,
            List<ScriptSourceSegment> selectedSegments
    ) {

        int durationSeconds = script.getEstimatedDurationSeconds();

        String filePath =
                "generated/videos/script-" + script.getId() + ".mp4";

        return new VideoAssemblyResult(
                filePath,
                durationSeconds
        );
    }
}