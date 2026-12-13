# Boiler G2 installation — 7 November 2026

The owner approved the horizontal main boiler with its secondary standing feedwater tank. The exact build-v11 source/export was retained. The runtime GLB is installed at `assets/buildings/power/boiler_g2.glb`, metrics and acceptance evidence at `art_source/power/boiler_g2_metrics.json` and `boiler_g2_acceptance.json`. Editable `.blend` remains in `.asset-image/boiler-g2/build-v11/`.

The catalogue now routes `boiler_g2` through the power factory as a placeable prototype, following the existing promotion policy: construction/research data are provisional and processing is not configured. G1's recipes, worker slots, ports and geometry are unchanged. G1 received a link to supplementary measured design metrics, enabling a real ladder comparison without rebuilding it.

The full ladder preview passed **249 checks**: contract 36, candidate 190, legibility 7 and ladder 16. Measured primary-shell length is 3.12 → 3.80 m; strategy silhouettes differ by **29%**. Live installation passed **4,613 checks** across schema, catalogue, port heights, generated-module placement/factories, asset contracts and original-boiler regression. An additional test of the installed, texture-deduplicated G2 passed **190 checks**.

The first full promotion attempt was restored because `style_tokens_test` failed on the unrelated assertion `burner_g3 is painted as metallurgy`. The restored baseline without G2 reproduced the same sole failure (539 checks); with G2 the same failure appeared among 545 checks. Both logs remain preserved. This issue is unresolved and is not reported as a passing full suite. The second narrow installation required all the other promotion checks and retained this differential baseline evidence in its acceptance sidecar.

Texture deduplication reduced the runtime GLB from 8,384,184 to 2,832,356 bytes and references 21 existing external images. The installed-only test found disabled mipmaps on five shared texture import sidecars: the three `condenser_g2_InsulationLagging_*` maps and `compressor_g2_CoatedCabinet_color/roughness`. Those exact sidecars were backed up and mipmap generation enabled; pixels and geometry were not changed. This also corrects mipmap sampling for other consumers of the shared maps.

Actual catalogue-loaded SW/NE/strategy captures passed. A fresh runtime measurement after the import correction recorded 447,050,536 bytes of total scene texture memory and a 75-draw visible/hidden delta for G2 on Apple M5 Pro / compatibility renderer. These are scene measurements, not per-asset GPU timing or a crowded-map performance certification.

Evidence and backups:

- [Machine-readable installation record](installation-2026-11-07.json), [authoritative manifest](manifest.json).
- `.asset-image/boiler-g2/installation-2026-11-07/`: scripts, receipts, first failed attempt, restored-baseline log, shared import backups, final installed candidate test and actual game captures.
- `.asset-image/promotions/boiler_g2-20261107-232114/`: successful scoped installation, exact catalogue/file backup, import and regression logs.
- `.asset-image/boiler-g2/preview-ladder-2026-11-07/`: full ladder evidence.

All declared build dependencies matched before installation. Later parallel batch work edited other modules in `thermal_chemical.json`; the Boiler G2 scoped brief hash remains unchanged. That whole-file drift is recorded rather than rewriting the historical approved build provenance.
