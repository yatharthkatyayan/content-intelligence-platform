# Engagement-Bait Anime Short Baseline

Updated: 2026-10-04

## Creative goal

Engagement-bait Shorts should feel like a provocative fan argument backed by
actual anime receipts, not a neutral recap with a question appended at the end.

Default structure:

1. provocative thesis aimed at a real fandom disagreement;
2. immediate source receipt;
3. short creator interpretation/roast;
4. contrasting or cross-episode receipt;
5. contradiction/reversal;
6. payoff;
7. debatable final question that directly follows from the evidence.

The older roast -> concession -> rebuttal structure is optional. Do not force it
onto tragic/serious topics when a thesis -> receipts -> reversal structure is
stronger.

## Voice and roast style

Use contemporary Gen-Z conversational language when it fits the topic. Examples
of the accepted register include: "stans", "bro", "crashing out", "low-key",
"speedrunning", "defend your GOAT", and compact meme/tech metaphors.

The roast must remain evidence-backed. Do not add random slang merely to sound
young, and do not turn every narration line into a joke. The useful pattern is:

- roast/provocation;
- let the anime receipt play;
- concise interpretation;
- another receipt;
- stronger roast/reversal.

The ending should invite a defensible disagreement rather than rely on a false
premise.

## Framing rule

Do not force every 16:9 anime shot into the same portrait crop.

Before rendering, inspect representative proxy frames for every selected visual
range. First choose a source sub-range that actually contains the intended main
subject/action. Only then choose framing.

Use:
- subject-focused portrait framing for one clear dominant subject;
- FIT_BLUR/full-source preservation for two-character compositions, wide
  reaction shots, crowds, action crossing the frame, or shots where portrait
  would remove important information;
- natural shot boundaries when framing needs to change;
- separate creative scenes when adjacent source shots require different
  framing.

A crop cannot repair a semantically bad source range. Replace the range when
the selected footage shows the wrong character/action.

The media-worker shot analyzer's precise focusX should be used when available
instead of reducing subject position to coarse LEFT/CENTER/RIGHT buckets.
NARRATION_OVER_SOURCE should receive the same shot-aware framing capability as
PLAY_SOURCE.

## Geto / Gojo v2 lessons

The v1 render exposed several concrete failures:
- torso/hand-only footage was retained while narration needed a character
  composition;
- a two-character wide shot was portrait-cropped through its empty center;
- narration about Geto's moral deterioration used Haibara/hallway imagery;
- later wide Geto/Yuki material was better preserved as full-source rather than
  forced portrait.

For v2:
- trim source ranges to meaningful subject-bearing shots;
- drop redundant source footage when it does not strengthen the argument;
- replace unrelated narration footage with semantically correct Geto footage;
- use shot-specific portrait vs FIT_BLUR decisions;
- use a stronger Gen-Z roast voice while retaining source receipts.

The v2 script direction includes lines such as:
- "Geto stans are gonna hate this..."
- "Gojo is one bad minute from crashing out..."
- "Gojo had the nuke. Geto had the terms and conditions."
- "That philosophy is held together with duct tape."
- "the protect-civilians update uninstall itself"
- "speedrunning the exact crashout he prevented"
- "Geto stans, defend your GOAT..."

## Stable production choices

- am_michael narration voice
- orange creator/narration captions
- white source-dialogue captions
- no chibi/meme SFX by default
- approximately 70-85 seconds when the story supports it
- cross-episode receipts are encouraged when they materially strengthen the
  argument
- preserve emotionally important source footage long enough for the receipt to
  land; do not add cuts just to increase cut count
- no more than roughly three intentional render iterations before testing real
  viewer response
- cache/reuse heavy episode preprocessing and reserve GPU work for expensive
  processing stages
