# Installed Water Pumps G1–G3 — 2026-11-09

Owner approved the legibility-v5 appearance and all three installations. Final rebuilds were byte-identical to approved runtime geometry and materials; the editable Blender sources remain in staging. The transaction preserved unrelated work and backed up changed files.

All focused installed catalog, ports, module, asset, production, water-gameplay and render checks passed. Strict full-family preview: 468 checks. Human access: 1,810 checks. Actual installed front/reverse captures and lineup are in `captures/`. The initial transaction rolled back after catching absent mipmaps on externalised maps; standalone texture imports now explicitly enable mipmaps and the unchanged test passes.

G1 retains its existing two workers, recipes, costs and source rules. G2/G3 are placeable prototypes with no production recipe and provisional generated research/cost fields. The mechanisms have articulated rest geometry; no working animation was added.

Known unrelated baseline failure remains: `style_tokens_test` reports `burner_g3 is painted as metallurgy`; it is retained as a failure, not counted as a pass. See `installed.json` for logs, hashes and backups.
