# Furnace G1–G2 appearance review

Status: awaiting owner appearance approval; saved Blender sources and GLBs, not installed. [Gallery](http://127.0.0.1:8734/furnace-finishes/).

G1 occupies **10×10 m**, with the existing 55° charging lift and its receiving bin/supports rotated together by 30° around the furnace. The charge socket follows that rotation. Brick, refractory and soot retain their original maps, UVs and weathering. Shared forged iron and working steel replace the old structural finish; shared concrete is limited to foundations and feet.

G2 is a new **12×10 m TL4 electric arc furnace**. Its broader, lower vessel is differentiated from G1 by the three graphite electrodes, individual arms, mast, copper buswork and transformer vault. The grey cooled shell panels, dark cradle, blue lid, refractory openings, supported lagged off-gas duct and dedicated cooling loops have distinct surface roles. Scrap uses a visible powered skip; flux has a separate elevator. The roof has real electrode and service penetrations. Tap and slag channels are open, gravity-directed troughs.

## Placement contract

CONTRACT.json is authoritative for the revised candidate geometry. source-brief-g2.json archives the original draft; its 5×5 footprint and stale offsets are not the current contract. G1 Port_air is (5,1.05,0); G2 Port_air is (6,1.05,0), in Godot metres. Aligning east boundaries shifts the upgraded G2 centre **1 m west**, reserving a **2 m strip on the west** and preserving the ventilation neighbour. That space must be available before upgrading. Other feed/coolant connections are not claimed to be interchangeable.

The long installed G1 and compact legacy-save variant remain unchanged. This pass does not implement placement or save migration. It defines and tests the geometry contract needed for that later integration.

## Verification

- 569 Godot checks passed: actual imported bounds, all marker positions in four rotations, mapped/opaque materials, triangle and surface parity, decreasing LODs and docking to the approved ventilation assets at a fixed neighbour position.
- G1: actual triangle checks keep the rotated lift clear of decks, rails and platform supports at every LOD. The material assignment stage preserves geometry; all untouched brick/refractory/soot face UVs and weathering are guarded.
- G2: 281/249/237 targeted mesh-pair checks at near/medium/far cover electrodes against lids/pipes, non-matching electrode arms, buswork against duct/mast/lid structure, and supply/return pipes against stairs, decks and charge structures. These are targeted rest-pose checks, not an exhaustive collision or swept-motion certificate.
- Seven shared style-token tests passed. Only the explicit furnace family allowlist was extended; no new general material textures.
- Author inspected isometric, reverse and top views in Blender and Godot, plus ventilation assembly views. No independent reviewer used.

| Grade | Near triangles / surfaces | Medium | Far |
|---|---:|---:|---:|
| G1 · Blast Furnace · 10×10 m | 14,884 / 7 | 7,328 / 7 | 3,686 / 6 |
| G2 · Electric Arc Furnace · 12×10 m | 50,867 / 36 | 23,275 / 35 | 11,061 / 35 |

These are measured geometry/material-surface costs, not FPS or GPU timings. GLB bytes, embedded texture sizes/hashes, builder/brief/kit/tool hashes and capture hashes are in manifest.json. Exact per-asset agent tokens are unavailable.

## Articulation and reproduction

G2 has separate furnace, lid, charge-skip, electrode and electrode-arm groups. They are an editable rest-pose candidate. No animation or motion validation is claimed; flexible buswork, cooling connections and charge/lid sequencing still need animated integration.

Build with background Blender using tools/blender/furnace_square_g1.py or furnace_arc_g2.py, --kind furnace_g1/furnace_g2, --output NEW_DIR and --project REPO. Each build validates CONTRACT.json and saves .blend, .glb and manifest.json. selection.json selects the exact revisions. Capture through tests/furnace_finishes_review.gd using the rendering shim, and tools/blender/review_render.py in background Blender. Run tools/package_furnace_review.py after visual review. Installed assets are not overwritten.
