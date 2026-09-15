package com.yatharth.contentplatform.content.video.assembly;

import com.yatharth.contentplatform.content.script.entity.Script;
import com.yatharth.contentplatform.content.script.entity.ScriptSourceSegment;

import java.util.List;

public interface VideoAssemblyEngine {

    VideoAssemblyResult assemble(
            Script script,
            List<ScriptSourceSegment> selectedSegments
    );
}