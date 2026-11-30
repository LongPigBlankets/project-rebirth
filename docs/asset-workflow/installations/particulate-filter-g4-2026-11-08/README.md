# Particulate Filter G4 installed — 8 November 2026

The owner approved the exact `g4-access-2026-11-08-v3` model. It is installed through the retort factory at `assets/buildings/particulate_filter/particulate_filter_g4.glb`. Metrics and acceptance evidence are under `art_source/particulate_filter/`; the editable source remains in its approved staging folder.

Before installation, every approved artifact hash and all declared current sources were verified. A 410-file source snapshot is preserved at `.asset-image/remaining-2026-11-07/filters/g4-installation-2026-11-08/approved-source-snapshot/`. All approved artifacts still match their recorded hashes. G1–G3 installed GLBs and metrics are byte-for-byte unchanged; all previous catalogue rows are unchanged. This task did not install the latrine.

Only G4's catalogue entry was added, following the established provisional prototype policy. Its processing remains unconfigured. Texture deduplication reduced the runtime GLB from 6,670,212 to 1,931,332 bytes and references 21 existing images. Geometry and image pixels were not altered; no additional mipmap correction was needed.

Installed validation passed:

- Schema 1,313; catalogue 967; port heights 905; generated-module placement/factories 1,434; asset contract 36: **4,655 checks**.
- Full installed G1–G4 candidate checks 764; legibility 23; ladder 38: **825 checks**.
- Five catalogue/candidate captures and full-family SW/strategy lineups: zero capture failures. Installed G4 and the full lineup were visually inspected.

The approved source's **117 human-access checks** remain attached by exact report hash. They cover sampled body envelopes against actual editable geometry, not safety certification or full human biomechanics. Installation did not rebuild or alter that geometry. Gates retain their approved static open service pose.

The pre-existing `style_tokens_test` assertion `burner_g3 is painted as metallurgy` remains the sole failure: 563 checks before installation, 569 afterward. Both logs are preserved. The complete project suite is therefore not reported as passing.

Fresh installed G4 runtime measurement passes its 128-draw delta budget at **105 draws**. Total measured scene texture memory is **451,725,434 bytes** on Apple M5 Pro / compatibility renderer. This is a scene measurement, not per-model GPU memory or a crowded-map performance certification.

[Exact installation, validation and runtime receipt](installed.json)

Evidence: `.asset-image/remaining-2026-11-07/filters/g4-installation-2026-11-08/` contains the source snapshot, approved artifact record, baseline, scripts, final strict-test logs, `installed-validation.json` and `installed-captures/`. The normal transactional backup and import/regression records are retained at `.asset-image/promotions/particulate_filter_g4-20261108-213330/`. Both module inventories now mark G4 reviewed and installed.
