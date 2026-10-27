# Forest pine cutout placement — V8 next scene

Source: existing complete original Windows PNG `ChatGPT Image Oct 26, 2026, 02_48_17 PM.png`, SHA256 `80c468493e3a9e71d5f1e29466a9db451eec5dbb0ab7932663da24c4697c0502`, 1086x1448 RGBA, inventory verified #7940.

Owner's forest reference has two tall green pine trees. Reuse the same complete PNG at two separate depths through the already deployed generic scene JSON renderer. Initial proposed positions (native 1672x941 pixels): left pine x184, y222, scale 0.30 at Z8.5; right-edge pine x1353, y44, scale 0.429 at Z6.8. The right tree naturally extends beyond the frame. Both are behind boy Z5 and in front of meadow Z14. Preserve all six existing cutout objects and their precise positions and hashes, including foreground rocks at Z4.0 and Z1.4. The original pine silhouette is complete, even where it extends offscreen.

Scope: scene-data-only changes; render new Windows still with two additional pine instances, compare to supplied reference, revise JSON coordinates if needed, save exact world transforms and verify replay. No new renderer, code, dependency, deployment, other foreground trees, or camera motion. Artistic approval pending.
