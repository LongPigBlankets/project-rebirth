# Chamber, burner and injection-lance material review

Decision: **owner review; staged candidates only**. Nine candidates rebuilt in order: Process Chamber G2–G4, Burner G1–G4, Injection Lance G1–G2. Process Chamber G1 is unchanged; the agreed next finish pass began at G2/TL3.

Reviewer: primary author, not independent. [Engineering interpretations and primary sources](ENGINEERING.md) distinguish confirmed builder intent from educated material guesses. No new texture family, paid image request or child agent was needed. Each editable Blend and runtime GLB is downloadable from the HTML review, with per-object surface decisions and provenance.

## Appearance and component decisions

- Foundations use FineConcrete, thermal coverings use InsulationLagging, and furnace linings/roofs retain refractory. Brick and hot effects remain distinct.
- The G3 converter shell now reads as dark ferrous steel instead of a soot-only surface. Hot trunnion carriers are dark metal; cool structural paint remains metallurgy blue-grey.
- Burners retain early iron/brick and gain cleaner later coatings. The G3 recuperator is a separate bare alloy finish; its hot-air duct has insulation.
- The consumable lance retains its ceramic coating. The cooled lance distinguishes satin metal, machined running surfaces, metal-sheet preheater lagging and coated controls. Gauge faces, glass, cable insulation and process effects are preserved.
- All nine belong to metallurgy in the current catalogue. Initial Blender burner views incorrectly used power burgundy; the delivered renders use the actual blue-grey metallurgy tint, verified against Godot.

## Measured geometry and rendering cost

Surfaces below exclude the connector-band surface, matching the existing candidate contract. Draw deltas are viewport counters with each asset visible versus hidden in the real paused scene, including rendering passes. They are not GPU milliseconds or a crowded-factory benchmark. Frame p95 was approximately 8.6–9.6 ms including vsync on Apple M5 Pro / Godot compatibility rendering. Texture-memory counters in the linked runtime records cover the whole scene, not incremental per-asset memory.

| Candidate | Near / medium / far triangles | Near surfaces / original limit | Measured visible draw delta |
| --- | ---: | ---: | ---: |
| process_chamber_g2 | 16,430 / 8,252 / 4,458 | 18 / 16 | 95 |
| process_chamber_g3 | 19,458 / 9,004 / 4,922 | 16 / 16 | 85 |
| process_chamber_g4 | 20,976 / 10,358 / 5,704 | 25 / 20 | 130 |
| burner_g1 | 5,952 / 3,156 / 1,752 | 7 / 10 | 40 |
| burner_g2 | 6,700 / 4,012 / 2,180 | 7 / 10 | 40 |
| burner_g3 | 10,232 / 5,996 / 2,956 | 12 / 10 | 65 |
| burner_g4 | 8,832 / 5,536 / 3,092 | 8 / 10 | 45 |
| injection_lance | 9,774 / 5,702 / 2,732 | 9 / 10 | 50 |
| electric_injection_lance | 12,366 / 6,770 / 3,268 | 12 / 10 | 65 |

**Production surface limits are unchanged.** G2/G4 chambers, G3 burner and G2 lance exceed them. Visual drafts were built/tested with explicitly recorded proposed study allocations (18, 25, 12 and 12). Those proposed allocations remain separate metadata; standard production builds still enforce the original ceilings. These four require surface optimization or an explicit budget decision before installation. No triangle limit was raised. Do not describe successful study checks as production-budget acceptance.

## Verification

- Blender source reopen, packed textures, three LODs, bounds and port contracts passed for the candidate builds.
- The source finish policy hashes vertex positions, topology, assembly membership and transforms before/after assignment and asserts equality. All nine final builds include this evidence. Historical installed geometry can differ from current builder output because the shared kit evolved earlier; this pass added no modelling geometry.
- Blender finish-guard regressions passed: changed faces only, semantic colours, shared vertices, instancing copies, idempotence, token eligibility and labels.
- Isolated Godot candidate checks: chambers 788, burners 622, lances 226 checks, zero failures **against the documented study allocations**. Each preview also passed the 22-check shared contract suite.
- Imported material-factory checks: chambers 367, burners 156, lances 151 checks, zero failures. Checked albedo/normal/roughness textures, normal amplitudes, effective roughness, metallic factors and industry tint. Early Burner G1 intentionally needs only shared ForgedIron; its masonry remains original.
- Source chamber checks include sampled tilt/cover clearances, launder alignment and duct entry alignment. No comprehensive new swept-motion or all-mesh collision certification is claimed.
- Godot close, reverse, strategy and family-lineup captures reviewed. Blender family rows use fixed camera, scale and reflection environment. The G2 final regeneration has the exact same GLB SHA-256 as the tested G2 artifact.

## Remaining warnings

Lance style enforcement and legibility remain report-only under their pre-existing contracts. These are unresolved, not hidden by the zero-failure test summaries:

- STYLE_PROBLEM injection_lance Port lance_out: Tip_flare_core stands in front of the fitting (-0.00 m inside the edge)
- STYLE_PROBLEM injection_lance Port air_in: Air_in_flange stands in front of the fitting (0.01 m inside the edge)
- COVERAGE_PROBLEM injection_lance paint share 25.9 % is outside 0-25 % for TL3
- COVERAGE_PROBLEM injection_lance accent share 1.9 % is outside 2-8 % for TL3
- STYLE_PROBLEM electric_injection_lance Port lance_out: Arc_core_disc stands in front of the fitting (-0.00 m inside the edge)
- STYLE_PROBLEM electric_injection_lance Port air_in: Air_in_flange stands in front of the fitting (0.01 m inside the edge)
- STYLE_PROBLEM electric_injection_lance Port carbon_in: safety yellow (Airlock_cable_tracer) within 1.0 m of the port
- STYLE_PROBLEM electric_injection_lance Port electricity_in: safety yellow (Isolator) within 1.0 m of the port
- COVERAGE_PROBLEM electric_injection_lance accent share 13.1 % is outside 3-12 % for TL4

The tip effects at the connector mouth, inlet flange overlap and safety-yellow proximity require a focused connector/effect review before promotion. Colour coverage also needs attention before calling the lances style-complete. Existing burner/chamber geometry and all gameplay/animation behaviour retain their previous approval status.

## Reproducibility and approval

`manifest.json` links the exact build folders, GLB/Blend hashes, per-attempt results and measured costs. Each build preserves its source/tool/texture manifest and saved scene contract. The manifests record the study contracts used during construction; current production specs retain their original surface ceilings. Builder/reviewer token accounting is unavailable and recorded as null. Editable source remains available even where a production-budget gate is outstanding.

No installed asset was replaced, no catalogue mechanism was changed, and no approval was inferred from test success. Review the material appearance first; resolve the four surface allocations and lance warnings before game promotion.
