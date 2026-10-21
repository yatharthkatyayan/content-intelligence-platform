> **2026-10-21 OWNER-APPROVED POTENTIALMAN BATCH ONE FLAT MUSIC ARCHIVE — TERMINAL COMPLETE:** First ten approved meme Shorts have six rotated local soundtracks embedded and were physically **SHA-verified on Windows as a FLAT folder** `generated/memes/Batch One/`: exactly ten `01-...` to `10-...-audio.mp4` files plus `batch-one-manifest.json`, no meme-type child folders and **old ten nested type folders successfully removed**. [Original migration #5953](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5953) HTTP200; [independent same-data readback #5954](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5954) HTTP200 reusedExisting=true; exact manifest SHA256 `72e7e9987e021609eb106f584e0871ac4e56f39bd0e6fd9be6fef5043220f7a5`; guarded deployed worker SHA `3a51cdce6e616c104cb2baacd671ffd5faa245dc`, tests passed. Current authoritative inventory: `docs/short-production-runs/2026-10-21-potentialman-batch-one-release-index.json`; [full 10 audio-rotation hash receipts and migration ledger](docs/short-production-runs/2026-10-21-potentialman-batch-one-flat-audio-refresh.md). **Supersedes any earlier nested Batch One type-folder and silent-release instructions**; for FUTURE numbered batches, keep `generated/memes/{Batch Name}/` flat, meme type in manifest only, vary/rotate suitable audio from `generated/audio/meme` (avoid unnatural repeat or song truncation, prefer ending alignment where suitable). Existing unbatched `generated/memes/Minor Inconvenience/` cashier pilot, original silent `generated/videos/` renders, audio source files, and soundtest backups untouched; no `generated/final/` duplicates, no YouTube writes. Local downloaded soundtrack provenance and YouTube rights remain UNVERIFIED—review before publishing.\n\n## 2026-10-21 latest owner override — FLAT named meme batches with distributed music

**This overrides all older nested `generated/memes/Batch One/{Meme Type}/` rules in this file and old batch release receipts.** The owner explicitly requests **no meme-type subfolders within any numbered batch**. Batch One must contain exactly ten **music-added** selected MP4s directly under:

```text
generated/memes/Batch One/
  01-meme-...-audio.mp4
  02-meme-...-audio.mp4
  ...
  10-meme-...-audio.mp4
  batch-one-manifest.json
```

Use rotating/varied audio from `generated/audio/meme`, distribute compatible tracks instead of repeating the same audio everywhere, and document audio source IDs/hashes, selected segment, and usage status. `Meme Type` is metadata inside manifest only, **never** a folder inside `Batch One`. All future owner-named batches follow `generated/memes/{Batch Name}/` flat. The existing unbatched independently owner-approved pilot at `generated/memes/Minor Inconvenience/` is **not part of Batch One** and stays unchanged unless separately instructed. Preserve immutable `generated/videos/` silent originals, audio previews and source audio, with no duplicate in `generated/final/`.

**Migration safety:** prepare and SHA-verify all ten audio-added files; require source and old release manifests' exact expected SHA-256; stage new flat batch, swap only after complete verification, delete only the verified old Batch One nested folder tree after swap and new SHA readback, preserve rollback on failure. Never delete unknown files, other batches or original renders; do not upload/schedule to YouTube during local migration. Local audio availability is not permission to distribute copyrighted tracks. Binding implementation `media-worker/app/meme_batch_flat_archive.py`, release ledger `docs/short-production-runs/2026-10-21-potentialman-batch-one-flat-audio-refresh.md`. At this document stage implementation is code-staged; confirm real deployment/migration receipts before claiming terminal archive success.

# Human-readable local anime episode media collections — canonical P06 convention

**Effective:** 2026-10-18. **Owner:** Content Platform shared media finishing/archiving. **Status:** Required for all FUTURE recaps and highlights, and the source119 Sendai recap collection. This is a folder-only standard, not a file rename or new creative edit.

## Owner-approved meme Batch One (2026-10-21)

**PotentialMan Editz Batch One** is the first intended posting group of **ten** reviewed new meme Shorts, approved by the owner after P06. Keep the original meme-type categorization nested inside the batch:

```text
generated/memes/Batch One/
  Minor Inconvenience/
  Workplace Reactions/
  Clone Army/
  Skill Issue/
  Broke Sorcerer/
  Security Failure/
  Do Not Disturb/
  Anime Comebacks/
  Main Character Energy/
  Overkill/
```

Each subfolder contains its **one selected reviewed MP4 revision** and a hash/provenance JSON manifest, without any file changes or repeated encoding. The ordered publishing cohort (01–10, exact SHA-256 files) is recorded in `docs/short-production-runs/2026-10-21-potentialman-batch-one-release-index.json`. Future cohorts use `generated/memes/{Batch Name}/{Meme Type}/` only when the owner names one. Existing owner-accepted Mahoraga cashier r7 at `generated/memes/Minor Inconvenience/` remains untouched and is **not counted in Batch One**. Legacy single unbatched `generated/memes/{Meme Type}/` stays supported. Meme folders are **not** episode-named. No dual release copy in `generated/final/`; preserve immutable `generated/videos/` working originals. Batch release readiness does not authorize publishing, scheduling, adding sound, or presume copyright/reused-content clearance.

## 2026-10-21 owner rule: one format, one release collection (supersedes older final-folder duplication)

**Recaps and Highlights have exactly one episode-based release folder each; owner-approved Memes have one additional, meme-type-based release folder:**
- Recaps → `generated/recaps/{Anime} - Season {SS} - Episode {EE}/` (sequential central-story parts).
- Highlights → `generated/highlights/{Anime} - Season {SS} - Episode {EE}/` (independent high-impact moments).
- Memes → `generated/memes/{Meme Type}/` (comedy template/family, **not** episode number). Example: `generated/memes/Minor Inconvenience/` for the JJK Mahoraga `card declined → WITH THIS TREASURE I SUMMON` r7 approved by owner on 2026-10-21.

For ALL THREE modes, `generated/final/` is **not** an additional copy target. Original/revisioned renders in `generated/videos/` remain in place for review, retry, hash and reproducibility; they are NOT an additional published/release copy. After original source hash and P06/user acceptance, write exactly one hash-verified organized copy under the mode-specific collection and a manifest there. Do not delete or move prior exported files merely to retrofit this rule: source87 Episode2 five-Highlight export from #5562/#5563 legitimately wrote historical matching bytes to *both* `generated/final/` and `generated/highlights/JJK - Season 02 - Episode 02/`; those copies remain preserved until specifically asked otherwise. The pinned `media.final-short.promote-source87-episode2-highlights` action is **historical, one-batch only** and must **not** serve as template for new Highlights.

Both Recaps and Highlights must use the shared [AMV cinematic retention standard](AMV_SHORTS_EDITORIAL_PACING_AND_VISUAL_FINISHING_CONTRACT.md): engaging actor/action hook, source dub at natural 1×, truthful dramatic action, preserve strongest attack→impact→reaction mini-arcs, meaningful fast–slow–fast pacing and visuals-based edits, no forced zoom/pan or fake rapid cuts. Different scope: Recap selects central episode events; Highlight gives one standalone moment/mini-story. No guaranteed view boost is claimed; measure retention on YouTube later.


## 2026-10-21 owner-approved Meme archive and r7 style lock

The dedicated **PotentialMan Editz** meme collection is `generated/memes/{Meme Type}/`. Its folder name describes the recurring joke/template and MUST NOT be the anime, episode or database ID. Distinct approved originals in the same template category coexist with separate immutable per-video SHA/provenance manifests. **Do not place meme releases in Recaps, Highlights or `generated/final/`.** Preserve exact original bytes in `generated/videos/`; a release archive must hash-check source and output, never re-render or overwrite an old revision, and not upload/publish automatically.

**Owner-accepted canonical meme styling:** JJK S02E17 Mahoraga `meme-jjk-s02e17-mahoraga-card-declined-square-sdr-bold-r7.mp4` (SHA256 `c1b95fafe48bbbb27be55be8fa65d9ff1fe691ed8e2031f4b449f3412927ea68`). Future PotentialMan Editz meme Shorts default to native full-bleed 1080×1080 square (source matte removed **before** crop), uniform `PREMIUM_SDR_BOLD` look, readable outlined/shadowed small captions using AMV narration placement **when useful for the gag**, approved **Megumi + PotentialMan Editz image watermark bottom center**, no baked music/audio and meaningful visual joke setup→reaction→payoff. The renderer can still adapt caption placement and cropping to fit other jokes; visual relevance and face/action visibility take priority. The approved sample is the reference, not a mandate to reuse its exact scenes or words. No YouTube upload or music placement authorized by archiving.

## The folder the user opens must tell them WHAT the episode is

**Approved local Windows directory format, underneath the configured `CONTENT_PLATFORM_GENERATED_HOST_PATH`:**

```text
generated/
  videos/                                          # original/working rendered versions, unchanged
  recaps/
    JJK - Season 03 - Episode 12/
      source119-sendai-recap-part1-white-aml-brand-v5.mp4
      source119-sendai-recap-part2-white-aml-brand-v3.mp4
      ... (up to Part 6)
      recap-series-manifest.json
  highlights/
    JJK - Season 03 - Episode 12/
      <approved-unique-highlight-MP4s>                # future: only when P06/user approved
      <release-ledger-or-manifest>                     # future
```

For any anime the deterministic family is `generated/{recaps|highlights}/{Title} - Season {SS} - Episode {EE}/` using `media-worker/app/episode_collection_paths.py::media_collection_relative_path`. Examples: `generated/recaps/JJK - Season 03 - Episode 12/`, `generated/highlights/JJK - Season 03 - Episode 12/`, `generated/highlights/Demon Slayer - Season 02 - Episode 07/`. Maintain the same show display string for an episode across recap and highlight collections; keep episode numbers zero-padded. Avoid `source119`, database IDs, source hashes, internal candidate IDs or job IDs as the visible **directory** name. Existing MP4 filenames MAY retain source/job IDs; renaming files is unnecessary and increases provenance/collision risk.

## Life-cycle rules

1. The original `generated/videos/<exact-version>.mp4` remains the authoritative locally rendered byte source, never silently modified or deleted when organizing.
2. Each collection gets its own human-readable subfolder; recaps and highlights are SEPARATE because their release strategies differ. Do not mix their MP4s in one folder. Organize only after actual output hash and user/P06 selection as appropriate; a folder's presence does not grant legal rights, final QA approval or YouTube publication readiness.
3. Put identical verified MP4 bytes in the collection; verify original→collection SHA256. Preserve original filenames; use a `manifest.json`/series-specific manifest containing internal sourceContentId, anime title, season/episode, part/idea linkage, revision/hash, review/publish state, original render origin, and creation date. Keep internal IDs here, not in the folder name.
4. Don't request user PowerShell, downloads or manual file copying. Prefer the allowlisted local media worker control and verify actual Windows host-mount output independently. No uploads or YouTube scheduling from this task.
5. The current already-accepted six-part Sendai collection formerly at `generated/recaps/source119-sendai-r2/` is atomically renamed on the SAME host mount to `generated/recaps/JJK - Season 03 - Episode 12/`, after verifying six pinned source/copy hashes and the prior manifest. A previous-manifest backup is preserved; current manifest paths are rewritten for the new directory. MP4 contents remain untouched.
6. Future highlight production must use the equivalent `generated/highlights/JJK - Season 03 - Episode 12/` when a highlight passes review/final collection selection. The existing independent source119 Highlights owner #3486 and currently stored highlights are NOT bulk-migrated or altered under the recap task; that lane implements actual highlight collection placement before its next delivery.
7. The human-readable folder name must be derived from source episode metadata, not selected by AI to resemble another anime/episode, and must be safe for Windows. The shared helper validates label characters, season/episode integers, and collection enum. Extend examples/canonical title mapping through reviewed source identity, not arbitrary user-supplied filesystem paths.

## Publishing/retention handoff

Short-form serial recaps belong in one ordered YouTube Shorts **Show** (if available) or sequence playlist; highlights are separate discoverability assets that can route to the show, especially Part 1. YouTube Studio uploads/scheduling remain user-only. Each recommendation for exact release timing requires a fresh channel Data+Analytics preflight and user Studio rights/schedule verification; cached daily analytics cannot confirm a release window. Source rights/reused content YPP policy remain separate from the archiving format.

**Operational validation:** The source119 direct local archive is entered through exact control `media.sendai-recap-series-archive` (no caller paths); the true host folder and all-six hash/manifest readback must be confirmed before declaring the rename complete.
