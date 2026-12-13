# Water pumps — implementation handoff, 8 November 2026

The approved tall family is implemented in `tools/blender/water_pump_builder.py`. Frozen builder SHA-256: `478a3477a92f7301a6edbc0cc61073bc9d5f1af6eaa3a9283a1afb8bd9f65673`. The builder uses the shared candidate kit and existing material tokens/maps; it does not change shared geometry helpers. All dimensions are actual Godot metres. Sources remain staged, with no installation performed by the builder agent.

## Final physical arrangements

- **G1 (`pump`), 10.50 m:** two low parallel hand levers, a pinned connecting link and guided force-pump piston feed a supported pressure riser. Separate inlet/outlet clack housings identify the force-pump topology. A square planked atmospheric header with a compact sloping weather cover supplies a separate gravity downcomer to an open low spout and trough. Overflow is independent. Intake remains concealed beneath the base. Timber floors have actual shallow tongued board joints, and existing shared timber maps use restrained directional grain. The low stopcock has a connected south-reaching lever that can be reached from the collection stance.
- **G2 (`pump_g2`), 11.00 m:** a ground-level motor and sealed turbine head feed the pressure riser through a check valve on the horizontal head run. The sealed surge vessel branches downstream of that check and before the fill isolation valve. Its direct crown manifold reaches a real relief-valve body and charging fitting beside the first service bridge; the relief discharge is separate from the atmospheric header vent and overflow. The west-facing isolation handwheel is at 1.55 m and is reached from adjacent ground. The high round header has a civic-coated lower wall and plain steel upper wall. Its independent gravity downcomer supplies the exact east water connector and public tap.
- **G3 (`pump_g3`), 10.98 m:** the lower receiver/pump/polishing stage, refrigeration shelf, honeycomb rotor and upper regeneration/evaporator equipment occupy the tower height. Process air and the closed regeneration loop are separate. Hot regeneration air enters the rear small-sector plenum; moist air leaves the opposite front plenum for the evaporator and returns to the fan. Refrigerant has its own compressor/condenser/receiver/expansion/evaporator path. Upper condensate passes through a local liquid trap, a visible air gap and hollow funnel into a vented gravity downpipe; a second air gap enters the low raw receiver. Water then passes through the delivery pump, mineral cartridge and UV barrel before the outlet/tap. The final low tap branch runs behind the polishing service positions at Z=0.34, with a supported spout between those positions. Exposed spouts and the dry-air cowl have open mouths.

All fixed hardware fits the existing 4×4 m plot. G2/G3 preserve the east-facing `water_out` anchor at (X=2, Y=0.65, Z=1). G1 retains ID `pump`, two workers and no network connector. No economy, source-mode, recipe, capacity or usable inventory changes are introduced by the geometry.

## Access and motion

The east maintenance bay is X=0.55…1.95 m. Alternating north/south ladders have centre X=0.94, rung planes Z=±1.45, through-exit floor edges Z=±1.25, and opposite standing ends Z=±1.95. The X=1.65 bypass lets a person walk around the next flight before approaching its foot. Rungs finish 0.20 m below the receiving floor, flared handholds continue above it, and gates park on the inner jamb clear of the dismount jog. South support posts stop at their highest actual bearing deck.

G1/G2 landings are 3.1, 6.1 and 9.1 m; G3 landings are 2.6, 5.3 and 8.1 m. Short supported bridges connect the bay to reachable service faces. Independent saved-mesh audits include 1.84 m body/head envelopes, sole support, turns, ladder transitions, open gates, service reach and ground operator positions. This is a sampled geometry/access review, not a climbing animation or standards certification.

Editable articulated rest-pose groups are preserved: G1 `LeverAssembly`, `Piston`; G2 `PumpShaft`, `GuardedDriveHub`, `TapLever`; G3 `DesiccantRotor`, `ProcessFan`, `RegenFan`, `CondenserFan`, `DeliveryTap`. No working animation is claimed.

## Evidence at handoff

| Candidate | Verified build | Near / medium / far triangles | Surfaces | Independent access checks |
| --- | --- | --- | --- | --- |
| G1 | `builds/pump-v6` | 9,320 / 6,152 / 4,812 | 4 / 4 / 4 | 559 passed |
| G2 | `builds/pump_g2-v4` | 15,404 / 8,752 / 6,012 | 12 / 11 / 11 | 604 passed |
| G3 | `builds/pump_g3-v4` | 25,690 / 12,980 / 8,196 | 16 / 16 / 16 | 647 passed |

All paths above are under `.asset-image/water-pumps-2026-11-08/`. All three listed builds passed their strict build checks, including material coverage. Full-height Blender captures are under `renders/final/pump/`, `renders/final/pump_g2/` and `renders/final/pump_g3/`.

Coordinator completion: final provenance builds are `builds/pump-v6`, `builds/pump_g2-v4` and `builds/pump_g3-v4`. All build gates and exact-source access audits pass. G1/G2 GLBs are byte-identical to their inspected render sources. See `build-manifest.json` for final hashes and `geometry-review.md` for the independent verdict. Runtime preview and installation remain separate. No acceptance threshold was reduced.
