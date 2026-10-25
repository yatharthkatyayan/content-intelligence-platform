# Video Creative Categories — Registry

**Purpose:** stable creative/editorial *formats*. This registry is separate from `ContentType` (`SHORT` or `LONG_FORM`), input/source types, output aspect ratio, and `MediaProcessingJobType` (job execution workflow). A category does not imply a separate YouTube channel, publication permission or an automatic pipeline trigger.

## Registered category: MULTILEVEL_MULTILAYER_VIDEO

| Field | Canonical value |
|---|---|
| Machine ID | `MULTILEVEL_MULTILAYER_VIDEO` |
| Slug | `multilevel-multilayer-video` |
| Human name | **Multilevel / Multilayer Video** |
| Search aliases | Multilevel Video; Multilayer Video; Multi-plane Cinematic Travel; 2.5D Scene Flythrough; Depth-Travel Storytelling |
| Creative identity | Fly a **single continuous camera** through scene volumes containing many layered transparent individual props, revealing local activity and then the next major scene |
| Platform category representation | `src/main/java/com/yatharth/contentplatform/content/video/category/VideoCreativeCategory.java` |
| Canonical locked direction | [**Multilayer Depth Video Direction — primarily forward Z, worlds revealing worlds**](MULTILAYER_DEPTH_VIDEO_DIRECTION.md) |
| Definition | [Complete format contract and historical r1–r5 word rules](MULTILEVEL_MULTILAYER_VIDEO_CATEGORY.md) |
| Active versioned creative configuration | [**v2: forward-Z/world-behind-world requirement**](video-categories/multilevel-multilayer-video.v2.json); [v1 superseded historical baseline](video-categories/multilevel-multilayer-video.v1.json) |
| Proven prototypes | [Word r4 / r5 decision and actual render history](MULTIPLANE_DEPTH_TRAVEL_POC.md); [single-arrow Windows r1](short-production-runs/2026-10-25-lanka-premium-single-arrow-windows-r1-terminal.md) |
| Current showcase production | **Ramayana — Battle of Lanka**, Major Layer 1 `FOREGROUND_CHAOS` |
| Production maturity | **Category identified and code-taxonomy registered; isolated rendering experiments verified; unified multilayer story director/pipeline and full film NOT completed** |

### Independence from other formats

AMV V2/V3, anime recaps, Fishing/viral-hook-to-anime-payoff, memes, stickman psychological animation, image-led narrated Shorts, and depth-travel diagnostic word tests retain their own identities/settings. The word test is an **engineering reference**, not the only use of this new video category. The category can support long-form or Shorts, but the owner's active **Ramayana** production requires **horizontal 16:9 long-form**. It is **not** the Fishing 9:16 video style.

### Locked owner direction (2026-10-25)

**\"Multilayer depth videos\" means flying through stacked illustrated worlds; the camera primarily moves into depth along +Z through the current major scene and reveals the next complete illustrated scene already placed behind the current background/mountains.** The foreground frame → mid-scene subject → background reveal gate → transition → next-scene preload/reveal is the authoring grammar. No primarily horizontal side-scroll, slideshow, hard-cut/recenter, or dead-end mountain backdrop. Use the [canonical creative spec](MULTILAYER_DEPTH_VIDEO_DIRECTION.md) and [v2 machine-readable registry](video-categories/multilevel-multilayer-video.v2.json) for all future requests. The verified forest Windows r1 was a lateral-track technical test and is **not the new accepted scene-transition style**; the following local-only r2 attempt did not cross its mountain-gate before the 6-second render ended. See [r2 fidelity audit](short-production-runs/2026-10-25-cartoon-forest-depth-multilevel-z-r2-local.md).

### Scope of this category registration

The enum, canonical creative specification, and versioned registry entry **are now represented in the repository**. This does **not** add a database migration, an admin video-type dropdown, automatic orchestrator routing, a new production job type, or a worker API for arbitrarily structured scenes. Those require explicit later integration/validation. Existing pipeline defaults, media queues and Windows render artifacts are not changed by this registration.

When a new video is commissioned under this category, first create a scene-specific `MajorLayerPlan` (and sublayer + prop manifests), resolve its camera course, implement/reuse approved worker compositor and only then invoke an isolated, safely bounded render. Do not silently publish.
