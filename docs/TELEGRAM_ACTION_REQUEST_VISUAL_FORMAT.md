# Telegram control-bot notifications — visibly separate help, questions and permissions

**User binding decision, 2026-10-11:** On content platform work, whenever an agent sends a milestone/update through the connected Telegram bot, any **help needed / ask / permission request / choice** MUST be unmistakably segregated into its own visual section, not buried in an ordinary paragraph. This applies to all current and future chats, not only source119. Read this with `AGENTS.md`, `docs/AGENT_BOOTSTRAP.md` and the existing bot/control messaging rules. No API/library/bot rendering changes required.

## Required structure for all readable Telegram notifications

Use a plain Unicode text message (safe for Telegram plain-text fallback) with short lines and clear break boundaries:

```text
🎬 CONTENT PLATFORM · SOURCE119
Milestone: Full-episode transcript correction

✅ COMPLETED
• [Only actually completed verified work with exact counts]
• [Saved GitHub commit and relevant link]

⏳ STILL OPEN
• [Real next quality gate and current honest Spring/media status]

━━━━━━━━━━━━━━━━━━
🟧 HELP / ASK / PERMISSION
━━━━━━━━━━━━━━━━━━
Status: 🔴 USER DECISION REQUIRED
Request: [The one precise choice, permission or missing item]
Why needed: [Why agent cannot safely decide itself]
Options: [A/B only if genuinely needed]
Respond: [Exact Telegram/ChatGPT instructions; do not promise Telegram reply will autonomously resume chat]
━━━━━━━━━━━━━━━━━━

➡️ NEXT STEP
• [Completion-oriented upcoming work, whether gated or not]
```

If **no real user help or permission is currently required**, the help section must still be visibly separate for consistency, using:
```text
━━━━━━━━━━━━━━━━━━
🟩 HELP / ASK / PERMISSION
━━━━━━━━━━━━━━━━━━
No help, decision or permission needed now.
Continuing within already-approved tools and scope.
━━━━━━━━━━━━━━━━━━
```
But **do NOT label the whole message ACTION_REQUIRED** merely to request the next normal `continue` if no real human approval/blocker is needed. A progress handoff may say `NEXT: reply continue to initiate the next bounded ChatGPT turn`, clearly distinguish this navigation step from a security/paid-service/production approval.

### Urgency and actions

- Use `🟧 HELP / ASK / PERMISSION` and `Status: 🔴 USER DECISION REQUIRED` only for a genuine consequential user input; do not manufacture questions. When the item involves paid API access, upload, publication, deployment risk, policy change or source authorization, state that **no action has been taken** pending permission.
- Give relevant source/video time and enough short context for a user to answer in one message; avoid a dozen small requests over different messages. Group related exact actor word choices if genuine private dubbed audio must be listened to.
- User's last instructions already settle full-episode Spring READY (required), Whisper timing vs source-text verification, two integrated correcting passes, free-only tools, original English dub, and user-only manual YouTube upload. Do NOT ask permission again for these already decided details.
- If merely updating, show `✅ COMPLETED`, `⏳ STILL OPEN`, distinct `🟩 ...` section and `➡️ NEXT STEP` truthfully. A control `notification.send` HTTP202 is **queued**, NOT delivery success; when possible independently query `notification.event` and document actual DELIVERED/FAILED.
- Include issue/commit details and working URL without huge blobs/JSON in message. Use short conversational plain text, not unformatted trace logs. Preserve user-project rule that a true later-phase handoff should say `ACTION REQUIRED` only if user must initiate the next phase, distinguishing it from permission.

## Source119 example for current checkpoint

```text
🎬 CONTENT PLATFORM · SOURCE119
Audio / full-episode correction

✅ COMPLETED
• Preserved original 1,733 raw words and 140 cached windows.
• Applied 61 reviewed written-form/lexical text substitutions to
  a full-episode WORKING DRAFT overlay (NOT Spring).
• Recovered 99 source-timed local word hypotheses around 322–361s,
  where raw episode has only 5 co-timed indexed rows.

⏳ STILL OPEN
• Reconcile actual missing dubbed dialogue, phonetic conflicts and
  the two existing correcting-pass decisions.
• Final truthful full-episode Spring verification NOT READY.
• No render, paid operations or YouTube writes.

━━━━━━━━━━━━━━━━━━
🟩 HELP / ASK / PERMISSION
━━━━━━━━━━━━━━━━━━
No decision or permission required right now.
If precise actor-dub listenback becomes indispensable,
we will send a separate ORANGE/RED request with exact seconds.
━━━━━━━━━━━━━━━━━━

➡️ NEXT STEP
• Complete one consolidated episode-correction overlay, then
  submit and independently confirm Spring READY.
```

This is a format guideline, not proof a particular notification was sent.
