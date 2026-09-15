package com.yatharth.contentplatform.ai;

public interface AiClient {

    String generate(String systemPrompt, String userPrompt);
}