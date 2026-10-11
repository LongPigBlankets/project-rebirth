# Contactor G3 · TL4 regeneration unit

A staged standalone appearance candidate. G2 is appearance-approved; G3 is pending owner review. No live catalogue entry or existing approved mesh is replaced in this pass.

## Layout and upgrade contract

- Reserved plot: 6×6m, centred at the origin; envelope: 10.4m. Shared FineConcrete foundation and local recessed gas-pipe corridors. The low west/east gas flanges remain at 0.45m, so a uniformly solid higher slab would obstruct them.
- Absorber: 1.5m diameter, barrel y=2.0–9.7m, curved heads, 14 perforated trays at 0.45m spacing, three side manways.
- Regenerator: 1.2m diameter, barrel y=2.0–6.8m, curved heads and eight perforated trays at 0.4m spacing.
- Original four G2 connector IDs, positions and directions remain unchanged in all rotations. A fifth, north-centre heat inlet is added at 1.05m. It carries `medium_heat`, replacing the older brief's generic `heat` good.
- The heat receiver is directly behind its own throat, alongside the reboiler. It represents internal heat transfer, not an external buildable heat pipe or an additional fuel inlet.
- Stair flights, galleries and equipment spacing are fitted explicitly to this plot. The control cabinet is in the ground-level return-flight bay, leaving the first stair entrance clear. Gallery braces transfer load to the stair frame.

## Process arrangement

The absorber, lean-rich exchanger, heated regenerator, two circulation pumps and overhead receiver follow the loop shown in the [EPA-hosted amine process presentation](https://www.epa.gov/sites/production/files/2017-06/documents/robinson.pdf). This supports the equipment relationships, not the dimensions or process capacity of this game model.

Rich liquid leaves the absorber sump, passes its pump and the exchanger tube side, and enters the shorter tower. Lean liquid returns through the other pump and exchanger circuit to the absorber's upper trays. Make-up joins the lean suction at a deliberate tee. The reboiler has separate liquid draw and boil-up lines. Treated gas crosses a supported overhead knock-out and descends to the existing east connection; its drain returns to the absorber.

Tray apertures are actual holes. Alternate segmental downcomers and overflow weirs suggest stage-to-stage liquid flow; the geometry does not simulate hydraulics. The relief tail is separate from the normal gas outlet. Yellow coupling guards remain fixed; the named pump groups contain shafts.

The regenerator overhead is drawn through a small finned cooler and liquid receiver before the existing liquid spent outlet. This is an illustrative condensable/soluble-load arrangement. It is **not** a claim that dry CO₂ or H₂S becomes liquid in an ambient cooler. Cooler duties, reflux, independent acid-gas export and recipe eligibility need process/gameplay design before integration. The original brief already identifies the missing recovered-gas stream as an open question.

The north heat edge also shares the spent outlet. Whether a touching burner obstructs its pipe route remains an installation-rule question; preserving marker positions alone does not prove a complete connected plant can be placed.

## Materials and shape

Reuses shared satin steel cladding, working steel pipes, dark alloy structure, polished shaft metal, grey sheet cabinet, clean chemistry-green bands, safety-yellow rails and the common FineConcrete texture/UV convention. No generated texture or new brick material. TL4 paint and cladding use clean weathering attributes. Formed vessel heads and bends use curved geometry and split normals; those normals are rebuilt after nozzle booleans.

## Validation and limits

The builder checks all three LOD envelopes and surface attributes. Targeted triangle-intersection checks cover main process pipes against vessel shells, foundation, stairs, galleries, legs, braces and saddles, plus separate circuit pairs. The make-up/suction tee is the one intentional pipe-pair exception. Fitted nozzles and equipment joints are intentional; this is not an exhaustive collision certificate.

Godot checks imported bounds, named groups, all five port markers at four rotations and preservation of the four approved G2 positions. Captures include reverse, equipment close-ups, cutaways and LODs. The comparison uses the same camera and scale. Blender supplies an additional shared-reflection material view. Near/medium/far triangle counts, material surfaces, draw calls and measured scene-frame timings are in REVIEW.md and the manifest. Those timings include the scene and vsync; they are not isolated GPU cost.

Only static geometry is delivered. No pump operation, valve response, liquid simulation or live game installation is claimed. The agreed generic process-column cylinder remains a separate slot representation; this standalone plant is not automatically shrunk into a column.

Review is by the builder, not an independent agent. Hashes cover the approved G2 source, scoped and original briefs, builder/helpers, textures, runtime scripts, executable versions and output files. Token telemetry is unavailable and is recorded as null, not zero. No child agents or image API requests were used.

## Guardrail correction pass

The guardrail audit revises this staged geometry: see http://127.0.0.1:8734/contactor-guardrails/REVIEW.md. Earlier approval JSON continues to identify the original approved artifact by hash, not this revision. Shared access_guards.py supplies supported posts, top/mid rails, toe boards and explicit static closed ladder gates. Every helper post is ray-checked against an actual deck mesh. Extra captures cover every landing level. Gates are not animated or a certified safety system.
