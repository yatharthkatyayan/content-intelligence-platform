# JJK Season 2 recap playlist and sequential Related Video setup — manual Studio handoff

**Date:** 2026-10-19. **Channel:** Anime Moment Lab. **Scope/phase:** P07 metadata guidance for existing source86 S02E01 4-part recap, future-ready Season 2 continuation. **Owner:** only this metadata handoff, not source86/87/88 production. **No YouTube writes**, uploads, Studio actions, schedules or playlist modifications.

## Purpose and playlist decision

User requests the *playlist name and description*, and asks whether ChatGPT can edit existing uploaded videos and add Shorts **Related Video** connections for meaningful sequential viewing. A **season-wide playlist** is better than creating a new four-video playlist for each episode given user-approved gradual S02 and S03 recap series. If the user chooses an episode-specific playlist instead, the earlier alternative `JJK Season 2 Episode 1 | Hidden Inventory — Complete 4-Part Recap` from [source86 metadata package](2026-10-19-source86-s02e01-four-private-youtube-metadata-package-v1.md) remains valid. Do not create duplicates of an existing matching user playlist.

**Recommended playlist title:**

```text
Jujutsu Kaisen Season 2 Recaps | Watch in Story Order
```

**Copy/paste playlist description:**

```text
Watch Jujutsu Kaisen Season 2 in story order with Anime Moment Lab's original narrated recaps.

Follow young Gojo and Geto through the Hidden Inventory arc, meet Riko Amanai, discover the Star Plasma Vessel mission, and see how Toji Fushiguro enters the story.

START HERE — SEASON 2, EPISODE 1

▶ Part 1 — The Haunted Mansion: Utahime, Mei Mei & Gojo
▶ Part 2 — Gojo & Geto: Two Different Views of Strength
▶ Part 3 — Riko Amanai: The Star Plasma Vessel Mission
▶ Part 4 — Toji Fushiguro: The Assassination Contract

Watch from top to bottom. Every episode is divided into sequential recap parts, with new episodes added as they become available.

Featuring original English-language narration, commentary, and editing by Anime Moment Lab.

⚠️ Spoilers for the episodes covered. Jujutsu Kaisen and its original characters belong to their respective rights holders.

#JujutsuKaisen #JJK #AnimeRecap
```

This description only promises existing episode1 content and later episodes **when actually available**, not fake presently uploaded E2/E3 links. Add each real new episode block once user has placed parts in the playlist.

## Exact existing YouTube Shorts — playlist order and user Studio editors

| Position | Actual part | Current YouTube video ID | User Studio URL | Target for **Related Video** after target becomes public/unlisted |
| --- | --- | --- | --- | --- |
| 1 | S02E01 Part1 Haunted Mansion | `rdWyA_Rcz4A` | https://studio.youtube.com/video/rdWyA_Rcz4A/edit | `IqnP4iNF2_Q` (S02E01 Part2) |
| 2 | S02E01 Part2 Gojo/Geto beliefs | `IqnP4iNF2_Q` | https://studio.youtube.com/video/IqnP4iNF2_Q/edit | `GIVJbR55ZNQ` (S02E01 Part3) |
| 3 | S02E01 Part3 Star Plasma Vessel Riko | `GIVJbR55ZNQ` | https://studio.youtube.com/video/GIVJbR55ZNQ/edit | `CUaINCkNwTI` (S02E01 Part4) |
| 4 | S02E01 Part4 Toji assassination contract | `CUaINCkNwTI` | https://studio.youtube.com/video/CUaINCkNwTI/edit | **S02E02 Part1 only after its exact real upload/ID and eligible visibility are verified**; otherwise no next-link yet, or deliberate Part1 loop only if user prefers |

Continue ordered list for S02E02 Part1..N and S02E03 Part1..N **only after those videos exist as actual YouTube uploads**; the app/host media archive does not mean uploaded. No episode2 YouTube ID is claimed as of this handoff.

## Can ChatGPT edit uploaded YouTube videos or add Related Video?

**Not in this project under the current user-locked permission boundary.** The connected GitHub app can **write and verify code/docs**, and previously deployed local platform control endpoints can **read** authenticated Google Data+Analytics API. There is no connected, authorized YouTube Studio write action for ChatGPT in this session; more importantly [binding P07 rule](../PHASE_RULES/07_MANUAL_PUBLICATION_AND_FEEDBACK.md) requires **the user alone** change titles, descriptions, playlist membership, video Related Video fields, thumbnail, privacy, scheduling, publication or any other YouTube metadata. No Studio edits performed for this answer.

Uploaded Shorts *are editable by the creator* in YouTube Studio without reuploading (title, description, playlist membership, Related Video once eligible). Related Video **links to ONE of the user's channel videos/Shorts/Live per Short**, not directly to a playlist. It creates an in-Short clickable viewer-navigation link below channel handle; channel **Advanced Features** required. **The selected destination must be PUBLIC or UNLISTED**, not a still-private scheduled video; must meet Community Guidelines. Existing S02E01 4 videos were found PRIVATE and unscheduled in [2026-10-19 22:31 IST direct Data+Analytics preflight](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5278). Consequently **do not claim the forward Related Video links can be saved while all four targets remain private**.

**Official sources (verified 2026-10-19):**
- https://support.google.com/youtube/answer/14075157 — *Add a related video to your YouTube Shorts*. Creator: Studio → Content → open Short → Related Video → select eligible own-channel target → SAVE; advanced feature and public/unlisted rules.
- https://support.google.com/youtube/answer/10232933?co=GENIE.Platform%3DDesktop&hl=en-GB — *Manage playlists in YouTube Studio*; create, edit title/description, manually add videos, sorting when supported.
- https://support.google.com/youtube/answer/57404 — *Edit video settings* after upload.
- https://support.google.com/youtube/answer/57792/create-amp-manage-playlists-computer?co=GENIE.Platform%3DDesktop — playback surface can vary; some Shorts-only playlists may not offer drag reordering. Check actual Studio/list UI and use the individual Related Video links to make forward sequence robust.

## Manual steps to make the sequence work

1. **Before publication, after user Studio rights checks**: Create or edit ONE Season 2 playlist in YouTube Studio → Content → Playlists. Paste title and description above. Add each existing S02E01 upload once, verify Part1→Part4 order manually if ordering control exists; don't conflate physical source archive with uploaded videos. Confirm desired playlist privacy and whether scheduled future parts appear to viewers.
2. Make the existing 4 recap Shorts public at the user's separately confirmed release, only if each **Restrictions/Copyright/Checks** is suitable and creator has accepted the release. The [fresh P07 manual timing receipt](2026-10-19-source86-four-private-recaps-fresh-youtube-schedule-p07.md) suggested an **audience-daypart hypothesis** for 2026-10-20 06:30 IST, not a guarantee or a Studio write in this task. If re-scheduling to a different date/time, run a fresh P07 data check.
3. **After target Shorts are Public or Unlisted** and **Advanced Features** is enabled: open each direct Studio edit link in table, choose the next numbered Short via **Related Video**, click SAVE. For Part4 wait until actual S02E02 Part1 is published/unlisted and linked, or leave the pointer empty; do not invent a future link or force a backwards loop when the goal is continuous watching.
4. Confirm from mobile/Shorts player that the outgoing next-part link appears under channel handle, opens exactly the right continuation, and the entire playlist's actual next part follows sensible S02E01→S02E02 progression. If Shorts-only playlist ordering cannot be manually rearranged in UI, rely on clean Part N titles/thumbnail and the verified Related Video chain rather than claiming playlist auto-order guarantees.
5. Update playlist description to add future episode headings only when those Shorts are truly available. Original anime rights/Content ID not cleared by Data API. Explicit user-only control over all Studio writes remains.

## Stage and read-manifest

- **Task type:** P07 editorial handoff and durable metadata document, not a P06 video-owner write. **Phase loop** 1.
- **Active branch:** `feature/engagement-bait-cross-episode-render` initially `a3b948e63f8df92fba8f9a5f8e9453bc4b07f946` 2026-10-19 17:06:50Z (main stale).
- **Read:** root `AGENTS.md`, `docs/AGENT_BOOTSTRAP.md`, `docs/PHASE_RULES/INDEX.md`, `docs/PHASE_RULES/00_GLOBAL_EXECUTION_CONTRACT.md`, `docs/PHASE_RULES/07_MANUAL_PUBLICATION_AND_FEEDBACK.md`, `docs/PHASE_RULES/OPERATIONS_AND_CONTROL_SAFETY.md`, `docs/short-production-runs/2026-10-19-source86-s02e01-four-private-youtube-metadata-package-v1.md`, `docs/short-production-runs/2026-10-19-source86-four-private-recaps-fresh-youtube-schedule-p07.md`, `docs/YOUTUBE_VIDEO_METADATA_TAG_SELECTION_STANDARD.md`, current official YouTube Help sources linked above. No YouTube write connector installed; plugin discovery returned only third-party vidIQ research support, not verified Studio write ability. No new fresh external Google API call is needed for naming/chain advice since no new release-date proposal is made.
- **Exit:** saved replayable playlist title, description, exact sequence, eligible Related Video manual setup, current constraints. **User action pending:** create/edit playlist and each video; Studio Restrictions and actual playback check. No changes applied to YouTube.
