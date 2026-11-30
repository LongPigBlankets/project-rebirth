# Particulate filters G1–G3 installed — 8 November 2026

The owner approved the exact v9 G1–G3 models. All three are installed through the retort factory, with runtime GLBs under `assets/buildings/particulate_filter/` and metrics/acceptance records under `art_source/particulate_filter/`. Editable sources remain in their original staging folders. G4 and the latrine were excluded from this installation.

The catalogue additions follow the existing provisional prototype policy: placeable models with provisional construction and research data, no invented processing recipes or worker assignments. Existing catalogue entries, gameplay settings and saves were not changed.

Before the separate G4 revision began, all declared v9 build dependencies and approved artifact hashes were verified against the workspace. A recoverable 409-file source snapshot, the approved family specification, manifest and catalogue backup are preserved in `.asset-image/remaining-2026-11-07/filters/installation-2026-11-08/`. Later changes to the shared G4 builder/spec are recorded separately from this exact-artifact approval.

Validation on the installed models passed:

- Schema 1,313; catalogue 962; port heights 895; generated-module factory/placement 1,419; asset contracts 36: **4,625 passing checks**.
- Strict candidate 527; legibility 17; G1–G3 prefix ladder 33: **577 passing checks** after texture deduplication and import corrections.
- Actual catalogue-loaded captures and installed candidate captures: six model captures, zero failures; batch SW and strategy lineups inspected.

The unrelated existing `style_tokens_test` assertion `burner_g3 is painted as metallurgy` remains unresolved. It is the sole failure both before installation (545 checks) and after (563 checks). Both logs are preserved. This installation does not claim a passing full suite.

Texture deduplication reuses existing images and leaves geometry and pixels unchanged. Installed GLBs are 852,536 / 915,532 / 1,040,008 bytes for G1/G2/G3, referencing 18 / 12 / 18 external images. The three shared `workshop_room_electrical_ReclaimedSheet_*` image import sidecars had mipmaps disabled; their exact previous versions were backed up, mipmaps enabled and the assets reimported. Other users of these shared textures receive the same corrected mipmap sampling.

Fresh runtime measurements after correction pass the declared 128-draw delta budget: G1 **55**, G2 **45**, G3 **95**. The measured scene reports 449,890,427 bytes of texture memory. This is scene memory, not a per-model allocation or crowded-map performance certification. The staged groups are articulated geometry; operational animation and processing are not added by installation.

[Installed artifact hashes, runtime and validation receipt](installed.json)

Evidence is retained at `.asset-image/remaining-2026-11-07/filters/installation-2026-11-08/`: `source-snapshot.json`, `receipt.json`, `installed-validation.json`, import/test logs, `mipmap-backup/`, and `installed-captures/`. The source catalogue backup and transactional install record are under `.asset-image/promotions/particulate_filters_g1-g3-20261108-083612/`. Both module coverage inventories now mark G1–G3 as reviewed and installed.
