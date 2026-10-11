# Required in-phase read, attempt and acceptance manifest template

Copy the relevant fields into the existing **ONE** active run/source checkpoint, rather than creating a fresh project phase or document for each attempt.

```yaml
phase:
  id: P03                          # owning P01-P07 phase; no arbitrary new phase
  sopSteps: "11"
  status: IN_PROGRESS              # NOT_STARTED | IN_PROGRESS | BLOCKED | ACCEPTED
  sourceContentId: 119
  workflowId: 35
  activeBranch: feature/engagement-bait-cross-episode-render
  commitSha: "<fresh HEAD SHA>"
  loopCount: 1                     # persists across chats; don't reset for new alias
  loopEvidence:
    firstAttemptResult: "<link/commit/result>"
    latestAttemptMaterialChange: "<real correction/accepted artifact delta>"
  phaseReadManifest:               # must actually READ listed materials before working
    - AGENTS.md
    - docs/AGENT_BOOTSTRAP.md
    - docs/PHASE_RULES/INDEX.md
    - docs/PHASE_RULES/00_GLOBAL_EXECUTION_CONTRACT.md
    - docs/PHASE_RULES/03_ORIGINAL_DUB_TRANSCRIPT_CORRECTION.md
    - docs/NEXT_SHORT_CREATION_SOP.md
    - docs/ANIME_TRANSCRIPT_VERIFICATION_WORKFLOW.md
    - "docs/short-production-runs/<exact-active-run>.md"
    - "docs/transcript-verification/<all-current-phase-records>"
  entryEvidence:
    previousPhaseAcceptedArtifact: "<current persistent id/hash/GET>"
    trueRuntimeState: "<actual state, not intended action>"
  requiredDeliverable: "<phase contract's COMPLETE product, not a plan>"
  acceptanceChecks:
    - name: "<real gate>"
      passed: false
      measuredEvidence: "<actual runtime/persisted/source evidence>"
  audioGateHandoff:                 # distinct owners; never conflate actor words with clock QA
    fullEpisodeLexical:
      ownerPhase: P03
      allActualDubSpeechInventoried: false
      twoCorrectingPassesReconciled: false
      verifiedEffectiveTranscript: "<fingerprinted artifact or null>"
      unindexedActorSpeechSidecar: "<grounded artifact or null>"
      unresolvedSpokenWordAmbiguities: "<count and evidence>"
      springReadyReadback: "<actual READY and zero-ambiguity GET, or null>"
    selectedNativeCaptionTiming:
      ownerPhase: P05
      status: NOT_STARTED           # starts after accepted P03 + locked P04
      selectedOriginalAudioScenes: "<scene IDs>"
      verifiedPerWordClockAndTransport: "<source-grounded QA artifacts or null>"
      renderedPtsSyncProof: "<actual measured QA or null>"
    important: "P03 may approve expanded corrected words without each new word's native clock; lexical uncertainties block P03, selected-scene time uncertainties block P05."
  unresolvedRealWorldContent:
    - "<genuine actor utterance / unverified scene / file / status>"
  next:
    ownerPhase: P03                # stays same unless ALL acceptance checks pass
    action: "<material new action addressing known root cause>"
  loop3Escalation:
    userExplanationRequiredBeforeLoop4: true
    userExplanationSent: false
    explanationEvidence: null
    userHelpOrPermissionNeeded: false
```

Rules: An incomplete document-read manifest cannot be marked complete; a flag review count is not proof of applied correction; a final artifacts field cannot be populated with a draft; never invent real user permission. On third failed loop, explain actual root causes + options to user, persist where and when explained and send notification with separate HELP/ASK/PERMISSION visual section. A fourth loop requires a genuinely new plan (and explicit approval if consequential). **A chat switch never resets this manifest.**
