# Battle of Lanka L1 — premium transparent prop production plan (2026-10-25)

## Owner's exact direction
Replace poor-looking code-generated/SVG arrow art with **richly illustrated high-quality original PNG props** matching the owner-provided photographic/painterly reference **Hail of Arrows in Flight**. The owner specified working **step by step** through the Phase 1 batch, beginning with arrow-single variants. Do not silently fill production with crude vector shortcuts. Build real independent alpha cutouts (not black-keyed assets or precomposited scenery), semantically named for future reusable multiplane 16:9 long-form scenes. **Owner approves each step before advancing to subsequent props**. Major Layer 2 remains out of scope.

## Planned asset sequence — 26 unique original sources, not placement count
| Family | Count | Planned canonical category |
|---|---:|---|
| Detailed single arrows | 6 | `generated/images/props/ramayana/lanka-foreground-chaos/premium/arrow-singles/` |
| Arrow volleys/clusters | 4 | `.../premium/arrow-clusters/` |
| Broken arrows and spear pieces | 3 | `.../premium/broken-weapons/` |
| Torn flags and cloth | 3 | `.../premium/banners-cloth/` |
| Splinters and weapon debris | 3 | `.../premium/debris/` |
| Shields/heavy fragments | 2 | `.../premium/heavy-objects/` |
| Smoke/dust wisps | 3 | `.../premium/atmosphere/` |
| Ember/particle overlays | 2 | `.../premium/particles/` |
| **Total** | **26** | |

Each source can spawn distinct parallax instances at independent XY/Z, rotation, aspect-aware scale, motion and blur, while avoiding recognizably identical repeated silhouettes. Major Layer 1 still uses eight semantic depth bands, each with many independent positions: micro atmosphere, hero arrows, near volley, broken weapon debris, cloth/banner, mid volley, heavy objects, smoke exit veil. Depth band ≠ one opaque planar card. The path navigates true gaps and never resets/recenters props.

## Arrow family — work in order, visual review before continuing
1. `arrow-single-01-iron-bodkin-crimson-fletching.png` — **first** premium hero arrow: ancient South Asian battlefield-inspired design, worn dark hardwood shaft, bound tapered iron point, muted brick-crimson feather fletching, rough leather lashings, subtle realistic edge wear. Isolated complete single arrow, **transparent RGBA**, no shadow, no particles, no text and no background, full silhouette visible. Reference: owner's multi-arrow photographic/painterly collage, but create a distinct original single arrow.
2. `arrow-single-02-wide-blade-bronze-saffron-feathers.png` — broad blade, burnished bronze fittings, saffron fletching.
3. `arrow-single-03-slim-piercing-dark-iron-black-feathers.png` — narrow long point, dark iron and umber-black feathers.
4. `arrow-single-04-barbed-iron-rust-red-fletching.png` — carefully distinct barbed tip.
5. `arrow-single-05-recurve-broadhead-aged-copper-fletching.png` — short broadhead, aged copper and tawny feathers.
6. `arrow-single-06-long-shaft-ceremonial-gold-ochre-feathers.png` — longer shaft, subtle restrained gold bindings, ochre feathers (battle-used, not fantastical neon).

## Quality and operational gates
- Generate native detailed high-quality transparent image assets rather than programmatically drawing SVG arrows; original controlled illustrations and reusable alpha are the priority.
- Verify real transparency, single-subject silhouette with clean feather edges, distinct head+shaft+tail, adequate crop-safe padding, fine texture and material coherence at native resolution. Prefer one arrow per file; clusters are a **separate** family.
- Preserve the existing 25/95 low-fidelity procedural PNGs and r1/r2 outputs as immutable history; premium originals use **different** semantic paths. No re-render, remote GPU, publish or Layer 2 work is authorized in this asset-generation step.
- The image produced in ChatGPT does **not automatically exist on the Windows worker**. Copy/register/hash-check on the host only after the actual image is available there; never claim it is already in `generated/images` or indexed. Record current status truthfully.
- Add owner approval/actual asset origin, content SHA, alpha status and final host path when verified. First step: create and visually review arrow 01 only; then iterate arrow 02–06 and the remaining families.

## Step 1 completed locally: detailed arrow-single-01 extracted with source alpha

- **Asset:** `arrow-single-01-iron-bodkin-crimson-fletching.png`; locally verified `/mnt/data/arrow-single-01-iron-bodkin-crimson-fletching.png`; **1209×555 RGBA**, transparent background (82.21% alpha-zero pixels; all four corners transparent), **187,953 bytes**, SHA256 `8ab56952f52ae1d11f6f8b215508957423140a72f9006ccff4fa7761a7b7cdb1`.
- This step **precisely isolated a single detailed arrow from the owner's provided `Hail of Arrows in Flight.png` RGBA reference**, preserving its original feather/wood/metal pixels and feather-tail motion smear; additional overlapping arrows were masked out. The result is a standalone high-detail reusable prop with genuine transparency, not a repainted SVG or an entire volley collage.
- Two image-generation attempts produced labelled **contact sheets**, not isolated ready-to-render assets, so those are **not counted as approved individual props**. The reusable Arrow 01 is the manually isolated reference-based PNG described above, pending owner's visual acceptance.
- Candidate future Windows host path **(NOT physically copied yet)**: `generated/images/props/ramayana/lanka-foreground-chaos/premium/arrow-singles/arrow-single-01-iron-bodkin-crimson-fletching.png`. Do not mark catalog registration, Windows asset copy, r2 material use, or image-generation provenance incorrectly.
- **Next stage after review:** create Arrow 02 as a distinctive **broad bronze/saffron fletched** transparent asset. Work one source at a time; do not move to clusters or major Layer 2 while first six singles are unreviewed.
