# Source119 Phase59B2 — original-dub phrase-clock correlation

**Scope:** five cached source-dub diagnostic lanes compared with the immutable 1,733 original full-episode medium.en words. No direct hearing by ChatGPT and no baseline updates. **Status: timestamp-integrity investigation OPEN; Spring verification NOT READY.**

Four exact contiguous multiword text matches in distinct regions have strongly correlated source-timing displacement:

| Dialogue evidence | Cached original-dub local word start | Original indexed word start | Source minus raw (seconds) | Reference |
|---|---:|---:|---:|---|
| Five-word question phrase near Kurourushi | 188.386 | 177.062 | +11.324 | #3102; original239–243 |
| Three-word technique phrase near Uro | 332.851 | 321.744 | +11.107 | #3088; original317–319 |
| Three-word friends/lovers phrase near Kenjaku | 392.176 | 381.067 | +11.109 | #3100; original379–381 |
| Seven-word feast analogy phrase near Ishigori | 512.344 | 501.001 | +11.343 | #3096; original542–548 |

The four source-minus-original offsets are approximately 11.1–11.34 seconds, suggesting possible **systematic timestamp displacement** in parts of the original episode transcript rather than four isolated lexical omissions. This remains a *hypothesis*, not proof of any specific chunk/offset bug. Longer or repeated lines may produce text matches between distinct utterances. Three other short/repeated phrases showed inconsistent shifts (+4.458, -16.359 and -24.475 seconds), demonstrating that **globally shifting every word by 11 seconds would be unsafe**.

**Binding handling:** keep all 1,733 imported original index/text/confidence/start/end records immutable and 140 source-fingerprinted windows cached. Do not silently retime originals or treat cached local aligned timestamps as automatically approved native source captions. Reconcile actual spoken phrase identity, source clip/utterance bounds and any versioned repair process separately. This finding strengthens the case for source-time-aware evidence lanes and conservative native caption gates.

## Focused 1411–1423 original-source audio check

[Unguided small.en diagnostic #3277](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3277) returned HTTP200 but zero words, despite CC indicating a short dessert phrase. Absence of machine output does not prove silence. An independent already-deployed original-English-dub-stream1 / English dialogue CC-stream3 [guided acoustic alignment #3278](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3278) returned HTTP200 and **six** local aligned words: This (1416.599–1416.944, confidence.754), is (1417.025–1417.147, .747), what (1417.187–1417.370, .830), it's (1417.410–1417.572, .884), eat (1418.735–1419.057, .598), dessert (1419.279–1419.883, .607). It explicitly rejected candidate words **like** and **to** as unscored/low-score, skipped an incomplete earlier cue and a non-speech cue, and returned `reviewRequired=true`. The resulting fragment is not a complete verified sentence, and no rejected word or CC timing may be invented as actual actor speech. It is **PARTIAL DIAGNOSTIC EVIDENCE ONLY**.

A separate bounded [last-source-tail local original-dub probe #3280](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3280) for 1692–1710s was initiated after #3278 ended, to help distinguish whether the absent final CC/raw words might conceal speech. At initial checkpoint its actual output was pending; do not claim silence/absence before terminal readback. Even zero ASR words would not alone prove silence without an audio-activity check.

**Next:** Review actual #3280 terminal readback, complete genuine original-dub omissions and unsafe actor word boundaries, finish source119's two targeted correcting-pass closeouts, submit approved complete Spring verification and independently confirm READY with zero ambiguous spans. The source119 square-frame/Topaz-style/per-shot grade experiment must remain after selected actor1.0× and Kokoro caption/TTS/audio/PTS QA. No paid software, whole-episode retranscription, stable audio-code changes, render or YouTube writes.

## Independent CC cue-clock crosscheck for four possible early raw phrases

Original embedded English dialogue CC cue ranges also land closer to independently source-aligned audio than to the raw full-episode timestamps: **cue31 183–191s** includes the same-question phrase near local188.386; **cue54 332–335s** includes the technique phrase near local332.851; **cue70 390–393s** contains the friends/lovers phrase near local392.176; and **cue97 505–514s** contains the feast analogy near local512.344. This is useful independent timing corroboration of a potential *source raw* placement defect, but CC cue clocks are approximate—not per-word proof—and repeated phrase identity still needs independent consideration. Source raw clocks remain immutable.
