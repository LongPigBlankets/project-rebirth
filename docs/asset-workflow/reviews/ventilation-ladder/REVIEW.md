# Ventilation G1–G3 review

Status: owner-approved appearance; not installed. [Open gallery](http://127.0.0.1:8734/ventilation-ladder/). Editable Blender and portable GLB pairs saved in build-v6 (unchanged G1) and build-v7 (raised G2/G3 caps), with all earlier attempts retained. No live asset/catalog installation.

- **G1 · Salvaged ventilation · TL2**: Material refresh of the approved hand-cranked blower: dark cast iron and working steel, with its original brick supports, wooden grip and optional engine bay.
- **G2 · Electric fan set · TL4**: Separate centrifugal supply and extraction fans, direct-coupled motors, filtered intake with individual vane pivots, an open extraction hood, lagged stack and a service stair.
- **G3 · Vacuum pump set · TL5**: Roots booster and liquid-ring backing-pump skid with separator, knockout pot and seal-water cooler. Separate supply and extraction fans retain the lower grades’ duties.

All three retain the 6×6 m footprint and the original west air (1.05 m) and north exhaust (3.2 m) port positions. Source JSON is preserved in source-briefs.json. BRIEF.md records the stale burner-docking claim and layout adjustments. Metallurgy-blue remains the brief’s current category colour; later industry-specific tinting can use the same paintable finish.

G2/G3 rain caps are raised by 0.30 m, with 0.40 m clearance above the chimney lips and extended stays meeting their sloping undersides. Their revised height envelopes are 7.1 m and 7.9 m.

## Review and checks

489 Godot checks passed, zero failures: all nine LOD imports, marker rotation and positions, G1 marker/drive-pivot parity with its installed baseline, bounds, opacity, shared maps, exact exported triangles, surface caps and decreasing LOD geometry. Seven shared style-token unit tests passed. Blender guards preserve G1 vertices, faces, transforms, and untouched-surface UV/weathering; exact G1 triangle totals and its nine-surface budget remain unchanged.

Targeted triangle-intersection checks cover the new stair treads/stringers/rails against the air delivery duct, G3 upper supports against its lower motor, the separator against suction/discharge ducts, and the booster frame against its interstage spool. These are bounded engineering checks, not proof of every possible contact or a swept-motion certification. Source inspection and isometric/reverse/top renders supplement them.

Corrections during author review: intake louvres now stay on their casing rather than rotating around the world origin; the stair rises over the fixed air outlet; upper pump-drive supports pass beside the lower motor; the booster bed has an opening for the interstage pipe; G3's extraction discharge runs in front of and around the separator; the cooler isolation valve sits on the actual return pipe. Hidden bores in internal piping were removed to meet the declared geometry budget; external port mouths and the stack top remain open. The owner-requested cap lift expands only the G2/G3 height envelopes; geometry and surface budgets remain unchanged.

| Grade | Near triangles / surfaces | Medium | Far |
|---|---:|---:|---:|
| G1 · Salvaged ventilation · TL2 | 12,844 / 9 | 6,660 / 9 | 3,356 / 9 |
| G2 · Electric fan set · TL4 | 19,322 / 23 | 7,542 / 22 | 4,142 / 22 |
| G3 · Vacuum pump set · TL5 | 31,222 / 15 | 11,746 / 14 | 6,528 / 14 |

G1 totals include the optional engine (default review hides it; a separate engine view is provided). G2's 8 individually articulated inlet vanes account for 8 additional surfaces at each LOD. New G2/G3 authoring ceilings are 40k/23k/13k triangles and 24 surfaces, declared before building; these are review ceilings, not an FPS guarantee or production approval. No dynamic lights were added. Textures are reused from the shared library and packed into review files; installation must use the project's texture deduplication path.

G1 retains the existing crank, pinion and coupling pivots/controller contract. New fan/pump/vanes/damper groups are separated for later animation integration. The new grades do not yet implement game speed control, recipe effects, vacuum production or blocked-state smoke. Vanes need radial hinge axes and linked actuation; they must not simply rotate together around the fan shaft. The G3 sealed internal pump geometry is a readable external depiction, not a cutaway simulation.

Review performed by the builder, not an independent reviewer. Final Blender and Godot captures include iso, reverse and top; Godot adds medium/far and a common-scale grade row. No fresh concept-image generation; source and packed-texture hashes, Blender/Godot versions and exact artifact hashes are recorded. Exact assistant tokens were unavailable; no child agents or image API calls.

Engineering references and interpretation: Greenheck's [direct-drive fan arrangements](https://content.greenheck.com/public/DAMProd/Original/10002/IPFPerformance_catalog.pdf) inform the separate motor/coupling layout. Leybold's [Roots blower documentation](https://www.leybold.com/en-us/products/vacuum-pumps/roots-blowers) supports the need for a backing pump. These references inform the visual layout, not a certified performance specification.

## Reproduction

Run background Blender with tools/blender/ventilation_ladder_builder.py -- --kind ventilation_gN --output NEW_DIR --project REPO. Update selection.json with all three outputs. Run tests/ventilation_ladder_review.gd through the Godot render shim; use tools/blender/review_render.py with --finish-environment --industry metallurgy for Blender captures. Then run tools/package_ventilation_review.py.
