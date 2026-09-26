# Water wheel G1 — rebuilt timber and iron assembly

Owner request: rebuild G1 first. Final output: `.asset-image/water-wheel-g1/build-05`. Owner approved the model in the next turn. The approved Blender/GLB/metrics are now installed on this branch; exact previous files are retained in `.asset-image/water-wheel-g1/pre-approval-backup`. See approval.json.

## What changed

The wheel is rebuilt around two jointed timber rims with smooth forged tyres, eight spokes per cheek, bolted hub cheeks and spoke straps. Twenty-four replaceable floats each have two timber boards at near LOD, seated on iron shoes. Cross ties connect the wheel cheeks. Wood grain follows the length of spokes, boards and rails, and follows the curved felloes rather than a global planar projection.

A thicker axle runs in three bank-side split journal housings with open bores, footplates, anchors, oil cups and rotating collars. Brick piers have distinct rough grey coping/footings. Timber service rails have braces and iron shoes. Shared ForgedIron matches the machining G1 baseline; FineConcrete differentiates the footing/coping from the brick. The guarded finish helper touches only changed iron/coping surfaces. Existing timber/brick textures are reused; every dependency is packed into the Blender and GLB artifacts.

Preserved: 3×3 footprint, undershot river placement, 1.05 m axle and east output, wheel centre, WheelRotor group, power behaviour and river-direction/froth integration. No stationary supports enter the wet strip. The paddle count changes from 32 to 24; all three new LODs retain 24 so the paddle silhouette does not change count with distance.

## Validation and cost

879 game checks pass: power-building/animation/river-direction contracts and port heights. The exported near-LOD GLB also passes 72 sampled phases covering 360°: no rotor/static triangle-surface intersections and no river/footprint envelope violations. An additional 96 flow-direction checks measure the actual rebuilt submerged paddle motion in world space for all four building orientations, both flow signs and the real river-current field at the preview site. The paddles move downstream and spray appears on the exit side. The river shader advects features along that same flow direction (p minus offset sampling); existing rotation code required no change.

Journal radial clearance is 14 mm; the bulky wheel assembly has at least 70 mm separation from the bank supports. Ninety-six actual-game frames sample a full turn; stopped and strategy views are included. Inspected isometric, reverse, plan, actual river and phase views. Sampled clearance is not a structural load-capacity or exhaustive continuous collision proof.

| LOD | Old triangles | Rebuilt triangles | Surfaces |
|---|---:|---:|---:|
| near | 3,568 | 9,804 | 6 |
| medium | 1,680 | 5,356 | 6 |
| far | 1,168 | 2,560 | 6 |

Near geometry remains below the existing 10,000-triangle acceptance limit; no limits were relaxed. The measured visible draw-call delta remains 34. Runtime measurements: Apple M5 Pro, GL compatibility, 1600×900. Whole-scene p50/p95 frame intervals 8.398/9.480 ms include vsync and surrounding world cost; they are not per-wheel GPU timings. Scene texture allocation is 173,913,255 bytes, versus 149,796,018 in the original assessment fixture; this is a scene-level comparison with different loaded finish resources, not a per-asset texture budget.

## Production record

Five build attempts are retained in the usage ledger. Attempt 1 failed a tuple/vector conversion. Attempt 2 exported but was 156 triangles above the intended 10k target. Attempt 3 removed unseen inner hub bolt heads and corrected support geometry, then the new sweep detected collar/base-plate overlap. Attempt 4 moved the collars clear and passed. Attempt 5 removed redundant internal caps at the full-ring seams and is the final validated export. No external image calls, no child agents. Builder and reviewer: the same primary assistant; token counters unavailable, recorded as null.

`waterwheel_geometry.py` isolates the rebuild from other legacy power assets. Its `oriented_block` and `arc_x` helpers provide member-aligned and circumferential timber UVs for future mill components. `tests/blender_waterwheel_geometry.py` checks the exported geometry. `render_review.py`, `verify_and_capture.py` and `package_review.py` reproduce the review. The full-game capture uses the existing river/froth fixture with ninety-six phases and hides scene labels/progress overlays for clarity.

Integration follow-up: the sweep now explicitly sets the imported Blender root to XYZ rotation mode so Euler assignments cannot be ignored. Rechecked all 72 phases successfully; geometry is unchanged.

Installed GLB reuses ten shared texture maps by decoded-pixel equality, retaining two glTF-composed roughness/metal maps beside it. This reduces the GLB from 9.01 MB to 1.27 MB. Approved staging GLB and Blender retain packed images; approval.json records both approved and installed hashes.

The first deduplicated import exposed disabled mipmaps on four newly referenced shared finish maps. Their committed import settings now enable mipmaps; installed power and river-flow checks pass after reimport.
