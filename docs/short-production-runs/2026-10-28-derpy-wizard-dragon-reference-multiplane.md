# Derpy wizard vs giant dragon — first-frame multiplane construction (2026-10-28)

## Status / source proved
Owner supplied flattened 1672×941 RGBA screenshot, visually the same as the original standalone derpy-meme wizard/dragon battle. Local uploaded screenshot SHA256: `23614f700b037a29293be77beee0f73584d96bab9045ea6b17e211fae73262b7`, pixel SHA `b0def8f3fceef7a39d65bc823d7c9244984c1b32ed708002135a1a08eb5c118d`. The owner Windows media worker independently identified its existing original PNG via [read-only inventory #7981](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7981) HTTP200:

- `C:\contentplatform\contentplatform\generated\images\Terrified Wizard Versus Derpy Dragon.png`
- **Windows original** SHA256 `666556f3bcc23f95f268164fd7bebce017e32c1da440e2fc5244af42fa688bdf`
- 1672×941, 1,908,822 bytes, no transparency.

These are **two different file hashes**: do not assert pixel equivalence without a Windows original pixel-digest readback; same filename family/dimensions indicate a likely match. Existing library catalog #7980 and root inventory #7981 found no separately usable transparent wizard/dragon parts. Do NOT substitute unrelated forest props or run a flattened JPG/PNG as one fake foreground 'multiplane'.

The reference-to-scene contract is `docs/MULTIPLANE_REFERENCE_TO_SCENE_WORKFLOW.md`. Reuse the already deployed generic PNG/SVG scene renderer: `media.multiplane-scene.render/inspect/verify` and do NOT develop any per-object renderer. Target **camera (0,0,0) silhouette and color match before motion**; user has not requested an MP4.

## Read the reference as a layered illustration
Listed back-to-front, all Z measured in existing generic scene units; higher Z farther. Initial projected pose of each unscaled full-canvas registration card can be `{screenX:0,screenY:0,scaleX:1,scaleY:1}` regardless of Z. Real-world X/Y/physical size are computed by the existing pinhole adapter so original screen registration stays fixed. If extracted to cropped complete assets instead, adjust pose by the crop's original image-space top-left and alpha bbox.

| id | Z | reference-space footprint, approximate | artist/asset requirements |
|---|---:|---|---|
| sky | 90 | whole canvas; blue sky/clouds | COMPLETE opaque sky behind everything, consistent cloud silhouettes, reconstruct concealed colors |
| far_blue_hills | 64 | horizon blue ridges about y320–740 | complete full-width low-contrast blue bands with alpha top edge and base to bottom |
| castle_silhouette | 48 | left castle towers x0–660, y135–640 | complete dark blue-gray castle, pointed turrets, red flag, black outlines, flat silhouette; finish occluded lower foundations |
| far_rock_spires | 39 | distant grey small ruins x560–1330, y560–805 | scenery card, no arbitrary narrow strip with hard-edge masks |
| sandy_hills | 30 | rolling ochre and slate foothills y600–941 | complete near-terrain underpainting and silhouettes |
| battle_ground | 23 | tan plane occupies lower quarter | complete ground under wizard/dragon, no baked-in foreground rocks or characters |
| dragon | 16 | x650–1672, y0–820; wing clips frame | whole character card, red body, beige horns/neck, claws, wings, teeth/eyes, original derpy expression, finish occluded shape where needed |
| dragon_fire | 14.5 | jagged orange-yellow plume roughly x730–1180, y330–650 | isolated energy overlay, detached flicks with proper alpha edges |
| wizard | 13 | x285–575, y525–855 | WHOLE wizard, hat, beard, scared face, arms/legs, staff, magic ball and blue energy lines; preserve disconnected emotion marks |
| left_mid_rock | 10 | silhouette x0–190, y460–840 | matte grey near rocks partly overlapping castle/ground; complete concealed bases |
| bottom_center_rock | 8 | dark boulder x650–1090, y800–941 | full large dark triangular boulder, independent z |
| right_near_rock | 6 | near soft-focus dark rock mass x1330–1672, y690–941 | complete foreground rock and partial offscreen mass with nearest Z |
| left_near_rock | 5 | black rocks x0–410, y705–941 | complete independently masked foreground rocks, alpha occludes wizard legs where geometry overlaps |

Z is a **first-pass recommendation**, not owner-approved camera-motion timing. It intentionally resembles the approved compact forest (multiple actors and landscape in Z5–90 rather than huge 1–1000 gaps). Dragon is huge due to **world-size solved from source silhouette** and not artificially placed farther solely because it is physically large. The castle is well behind both actors. Near-rock groups have meaningfully different depths for later parallax.

## Reference alignment and overlap invariants
1. At zero camera each visible source pixel must remain unchanged, especially wizard eyes/open mouth/staff and dragon face/fire, castle contour and layered mountains. Character alpha should respect original hand-drawn black contours.
2. Actual Z must determine occlusion when silhouettes overlap. Rocks over terrain, foreground across near objects where reference shows it, wizard in front of the castle, flame ahead of background but not incorrectly covering wizard face. A world renderer cannot fix alpha that does not spatially overlap.
3. **No tight rectangular source crops or pasted source fragments as final art.** Complete the concealed castle, rolling hills, ground and dragon parts behind one another. Hidden pixels have to be plausibly reconstructed because a flattened source cannot reveal them.
4. Do not create a new scene API for wizard, dragon or castle. Prepare original-derived, complete alpha PNG/SVG assets under categorized `generated/images/` paths and submit a SHA-pinned generic scene payload, save a new immutable revision, inspect worker PNG versus reference, revise JSON poses/data only as necessary.
5. The image's sky is NOT a camera environment/3D dome; it is a far flat world card.
6. Preserve simple intentionally drawn foreground, castle silhouette and all visible linework; no new extra props/detail. This is 2.5D art depth, not real volumetric 3D dragon.
7. No camera test or video until the owner approves exact first frame and source art.

## Phase checkpoints
- [x] Read active branch agents/workflow and validated generic scene history (V8 forest and its failure modes).
- [x] Identify **exact Windows source filename, byte SHA256, image dimensions** using real owner media worker (#7981), without inventing a source path.
- [x] Establish source image-space footprints and a realistic 13-plane depth/overlap blueprint.
- [ ] Check original Windows image pixel digest and visually compare it with the uploaded reference if possible.
- [ ] Prepare/verify **13 independent reusable complete transparent layers** on owner Windows, SHA-pin sources.
- [ ] Render `scene-derpy-wizard-dragon-opening-a1` via deployed generic JSON render, inspect original worker preview and independently replay verify. Iterate art/poses until frame-zero acceptable.
- [ ] Request owner artistic approval; only then discuss camera motion.

**Do not report a completed scene/opening preview until a real worker render and image inspection have receipts.**

## Windows source preflight verified
Source on owner Windows: generated/images/Terrified Wizard Versus Derpy Dragon.png, SHA 666556f3bcc23f95f268164fd7bebce017e32c1da440e2fc5244af42fa688bdf.
- Readback [#7982](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7982): HTTP200, source-only diagnostic revision scene-derpy-reference-readback-a1. Output SHA 2d6ac96da196d7012f66f039841a9db722f3b738145751b85e06984f3c15fc88.
- Owner Windows inspection [#7983](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7983), response split in two comments due base64 JPEG size.
- Independent replay [#7984](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7984): HTTP200 GENERIC_MULTIPLANE_REPLAY_VERIFIED, same output SHA.
- This one-plane reference diagnostic is NOT a completed multiplane image. It must not be presented as artistic scene QA or as a completed cutout stack.

## Preliminary mask extraction quality gate: FAILED
Local experimental GrabCut / simple RGB segmentation on the attached still lost portions of the dragon's googly eyes, white teeth and interior mouth, horn outlines and wing connections; floor pixels stuck to some foot segments. Not a valid reusable whole-object cutout. Do not deploy these incomplete assets. Same risk exists for the wizard face, beard and delicate staff/energy lines. Need supervised whole-alpha-art reconstruction and reference silhouette QA for each character, plus scenery underpainting behind them; never masquerade source fragments as full-depth art.
Phase 1 Windows source discovery, readback and 13-layer depth/overlap plan are complete. Phase 2 whole cutout creation and genuine Windows 13-layer render is NOT YET COMPLETE. The opening still has not passed owner visual comparison.

## Phase 2 real Windows execution — a1 first frame done, isolated-cutout visual QA failed
- One reusable generic scene art-pack generator was added (not per-character renderer): `media-worker/app/multiplane_source_decompose.py`, action `media.multiplane-scene.prepare-from-reference`; safeguard tests, controller route and capability registry committed. Windows deployed from feature branch at `b492a2597b7d3e46de4c04dbd234f0223dea28de`, healthy worker status [#7992](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7992).
- [Real 13-layer cutout and zero-camera scene render #7993](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7993): **HTTP200**, pack `pack-derpy-wizard-dragon-a1`, 13 different RGBA PNGs with explicit SHA256 and Z, composite revision `scene-derpy-wizard-dragon-a1`, Windows PNG SHA **dd20feb50ffc6fcaa30076a326425a16ef861d683a42cdeeceebd2c98afdb162**.
- [Actual Windows PNG screenshot inspect #7994](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7994) visually matches flattened reference from camera zero, but alone does not prove clean parallax.
- [Independent original cutouts and scene SHA replay #7995](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7995): HTTP200 GENERIC_MULTIPLANE_REPLAY_VERIFIED (13 layers, same SHA).
- Window file: `C:\contentplatform\contentplatform\generated\images\scene-renders\configurable-multiplane-v1\scene-derpy-wizard-dragon-a1\opening.png` and adjacent world-scene.json. Individual source cards are under `generated/images/scene-packs/reference-derived/pack-derpy-wizard-dragon-a1/`.
- Isolation QA of original transparent cards intentionally prevented false approval: [wizard #8000](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8000) reveals extra mountain patches and incomplete boots, [castle #8001](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8001) contains wizard art and a foreground stump, [dragon #8004](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8004) retains large sky/fire shapes inside mouth and some rock at feet. **A1 is NOT ACCEPTED for camera motion**, despite complete first view and technical replay. Initial dragon QA request #7996 had transient GitHub HTTP500; successfully recovered with retry #8003.
- Generic restoration addition permits `repaintPolygons` per source layer in JSON, not a new renderer or per-object code; intended to reconstruct occluded scenery behind wizard/dragon/rocks. New data only a2 source recipe `media-worker/assets/scene-packs/derpy-wizard-dragon/metadata/reference-mask-pack-a2.json` narrows masks and fixes isolated dragon details. Update requested [#8005](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8005). After healthy deploy run unique `pack-derpy-wizard-dragon-a2` on Windows, inspect isolated masks and opening, replay-verify, iterate until clean. Do not overwrite a1.
- No MP4 or camera flight is requested or authorized yet. Do not claim usable parallax until isolated alpha cards and hidden scenery art are visibly acceptable.

## a2 Windows check: REJECTED / a3 regression correction
- a2 generic re-paint-capable code deployed healthy at worker SHA `4ea7dd45fddd37cbcc7441d329e861704f0a2049` [status #8011](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8011).
- a2 [real pack render #8012](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8012) HTTP200, 13 independently hashed PNGs, scene `scene-derpy-wizard-dragon-a2` output SHA `00080269cc3400b64143ca03ef5c63f683a3cad7b0442f16445009b400bd1e52`. Screenshot [#8013](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8013) exposed visually unacceptable bright WHITE gaps and smeared canyon/mountain underpainting, especially between dragon and wizard. This is a **visible initial-frame regression**, not a successful scene. SHA replay verifies technical reproducibility ONLY.
- Root cause: operator-supplied `repaintPolygons` in scenery cards repainted original source pixels even where no closer cutout opacity actually covered them. Thus hidden art reconstruction erroneously became visible at the initial camera. First-view mismatch violates explicit owner instruction.
- Corrective **a3 data-only** recipe `media-worker/assets/scene-packs/derpy-wizard-dragon/metadata/reference-mask-pack-a3.json`: keeps refined wizard/dragon masks from a2, but removes every explicit `repaintPolygons`. The baseline underpainting is restricted to pixels **actually covered by nearer opaque layer masks**, restoring exact exposed original pixels. Immutable pack `pack-derpy-wizard-dragon-a3` submitted to Windows [#8015](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8015). Pending worker preview/isolated-art QA. No new deployment required; existing reusable renderer unchanged.
- Do not allow camera movement until isolated actor/mountain cutouts are visually clean. A2 rejected; A1 preserved as exact-image fallback.

## a3 camera-zero restored, alpha-card QA pending correction in a4
- a3 [Windows real 13-PNG render #8015](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8015) HTTP200; original-image camera-zero composition restored. Output revision `scene-derpy-wizard-dragon-a3`, SHA256 `e2580b9db6b9d51dcfd4fcfec1351746acbf241edb5399365b656ff78bd246cf`. Real screenshot [#8016](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8016) and independent 13-source [replay #8017](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8017) HTTP200.
- Full frame must not conceal imperfect independent masks: visual isolated alpha previews [wizard #8021](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8021), [dragon #8022](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8022), [castle #8023](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8023) show wizard legs/beard/staff contour incompleteness and minor surroundings, dragon mouth contains leftover sky/flame strips and ground near feet, castle includes a lower foreground-art region. **A3 frame-zero looks correct, but isolated cards are not approved for arbitrary camera movement.**
- Latest a4 **data-only** refinement in `media-worker/assets/scene-packs/derpy-wizard-dragon/metadata/reference-mask-pack-a4.json` redraws accurate wizard silhouette polygons, excludes main fire cone from dragon body card, removes known foreground from castle. Immutable a4 source pack submitted to user Windows [#8024](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8024). No new renderer or deployment for this revision.
- Continue actual worker screenshot and isolated alpha QA; never hide cutout errors behind perfect frame-zero source pixels. No camera video before owner still approval.
