# Asset: Process Heat Recovery G1 · Buried-header heat connector

Source of truth for geometry and contract: `docs/asset-workflow/batches/modules-2/briefs/thermal_chemical.json`
(`process_heat_recovery`), after the batch-2 review and revision, plus DECISIONS.md sections 1 and 2. This file is the
concept brief for the Sunburst wrapper; the prose actually sent is `prompt-vN.md`.

- Purpose and gameplay inputs/outputs: gathers the unused heat of up to six Burners, Gas Turbines, Hydrogen Turbines
  or Heat Batteries within 12 m, each through one buried pipe drawn in the module's own red/green map mode, and hands
  90 % of it to up to three modules touching its east, south and west faces. No fuel, recipe or workers.
- Real-world mechanism and primary references: the hot-blast main and downcomer of an ironworks stove house,
  1860-1900 — refractory-lined header on roller saddles, flanged branch offtakes, mitred expansion bend, bleeder stack
  with a counterweighted cap. Cowper's regenerative stove (1857); the Blaenavon and Ironbridge hot-blast mains;
  Babcock & Wilcox, *Steam*, breeching and flue chapters.
- Footprint in metres and maximum height: 3x3 tiles = 6.0 x 6.0 m; concrete raft 5.8 x 5.8 m; 7.4 m to the stack cap.
- Front/entry orientation; pivot and ground level: no front; the south-west camera sees the south and west throats and
  the pyrometer board. Pivot at the pad centre, ground at y = 0, raft top at 0.3 m.
- Worker count, working area and human control height: no workers. Damper chain wheels at 1.2 m, pyrometer board at
  1.35 m, both reachable from the ground on the south-west.
- Ports (type, direction, position, height): three single `heat` outputs, square 1.10 m throats centred at
  1.05 m, on the centre tile of the west, south and east edges, each inside an arched brick heat channel. No other edge port. The north side is the ground
  inlet: a header with 0-6 branches turning down into the ground, not an edge port and not a connector area.
- Main materials and intended age/weathering: TL2 — brick, dark weathered iron, refractory, concrete, brass
  instruments. Heat-class orange on the header, branches and throat pads; metallurgy muted blue on the plenum cap
  only (about 8 % of view). Sooted stack head; no gratuitous rust.
- Mechanical supports and important connections (revised after the owner review, 2026-09-23): header on two cast
  roller saddles on brick piers, anchored at the plenum nozzle; the inlet is a rake (owner's image): evenly spaced
  branches leave the header's south flank and each turns one 90-degree bend down into a round brick ground collar,
  with the nozzle in the middle as the handle; the header's ends stay closed; unused pads blanked, unused collars lidded. The stack is
  fed by an underground brick flue with one right-angle turn. Every run is straight and turns square.
- Moving parts and idle/active appearance: three sliding cast-iron damper plates rising through the channel crowns on
  counterweighted chains and hand winches with brass index plates, and the counterweighted bleeder cap. Running:
  raised plates, glowing channel mouths, cap lifted a few degrees.
- Approved reference images (explicit file paths): none for v1 — the "dream" pass runs without references.
- Features to preserve / avoid: preserve the branch count reading from the model, the three throat positions and the
  single tall stack. Avoid roofs or sheds, cables, fire equipment, red paint, any pipe lying on the ground, anything
  outside the pad, neighbouring buildings, text.
- Requested concept camera angles: one image, two views side by side — large elevated three-quarter from the
  south-west; smaller view from the north-east to show the header and branches (v1-v3). From v4 the second view is a
  strict top-down plan with no labels, to prove the right angles.
- Agreed concept request count, quality and iteration limit: owner asked on 2026-09-23 to "use the sunburst flow to
  dream it then iterate against that version". Budget chosen: one generate (v1) plus at most two edits (v2, v3), all
  at the wrapper's default medium quality, 1536x1024. Dry-run each first; no blind retry after an error.
- Runtime LOD, surface and texture budgets: new-family defaults — triangle multiplier 1.0, strict legibility; budget
  per the eventual spec (about 12k near for a 3x3 at this detail). No new textures.
- Owner review, 2026-09-23: v3 "looks fine as a first attempt" apart from two things. The angles are wrong: heat moves
  through underground pipes and heat channels that turn at right angles, and G1 may build them in brick or ceramic.
  And the pipes must end in a bend downwards into the ground: "like a rake where there's many pipes coming out of the
  ground and meeting into a bar then feeding into the main building". The owner asked for v4 as a new Sunburst
  generation at high quality: one request, `prompt-v4.md`, no reference image.
- Approval state: **concept, awaiting owner approval before modelling.** Three medium requests (v1-v3) plus one
  high generate (v4) agreed; nothing modelled.

## Deliberate reading of an ambiguity in the source brief

The source brief calls the hero "a brick drum hooped with iron bands", but its component text also puts 150 mm of
lagging under banded iron sheeting over the whole drum flank, which would hide the brick entirely and leave a TL2
module with no visible brick. v1 asks for the hero statement — exposed brick courses with iron hoops — and keeps the
lagging and sheeting on the three throat ducts and the header. Whichever reads better is folded back into the brief.
