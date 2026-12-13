# Joining G1 — detailed build design

Owner-approved concept v1; 8 x 6 m, maximum4.5m, TL2 manufacturing. Same port contract as brief. No installation authorised in this turn.

Coordinates are Godot metres, X east, Y up, Z south. Foundation top0.25m. Material palette: existing G1 manufacturing forged iron, machined steel only at journals/dies, timber benches, brick hearth, orange hood/jib accents, brass gauges/oilers. Pale aggregate is scoped to Joining; no shared maps overwritten.

| Assembly | Centre / extent | Access or physical requirement |
|---|---|---|
| Accumulator | x-3,z-1.65, top4.4 | Ring-weight travel between independent guides, clear of hearth |
| Hearth | x-1.30,z-1.8, hood top2.75 | Open refractory mouth to south; rear heat throat joins north port |
| Exhaust | y3.2,north edge | Supported continuous duct to north-facing port x3 |
| Shell and turning bed | x-1.25..1.25,z0.1,axis y1.7 | Hollow open-ended shell; four contact rollers |
| Hanging riveter | x0..1.95,z0.1,y2.03..3.4 | Lower horn enters open east end and contacts inside of upper seam; upper die opposes it |
| Jib | post x2.25,z-0.9,top3.95 | Braced slew arm carries two-point chain suspension; pose only |
| Pump | x-1.8,z2.15 | Three plungers, eccentric crank, bearings, guarded flywheel and oiler |
| Parts bank | x-4..-2.35,z0 | Bare iron rollers at0.8/1.5m, upper chute to rivet bin |
| Outfeed | x2.7..4,z0 | Bare iron rollers; no adjacent module overlap |
| Bench / vice | x1.1,z2.2 | Tool access from north, clear south-east scrap lane |
| Tool rack | x0.5,z-2.6 | Reachable tools; clear of duct supports |

Pressure circuit: mechanically driven water pump -> accumulator base inlet -> stop valve/gauge -> separate supported main -> jib swivel -> flexible hose -> cylinder. Return hose goes from valve to small pump supply reservoir. No connection to flue/heat.

Heat: north refractory throat atx-3 routes behind accumulator to hearth. Fume exits hood into continuous north duct, turns to correct north-facing mouth. Source heat transfer has no inventory fuel input.

Articulated source groups: weight, jib/frame, ram, turning rollers, pump flywheel. Geometry is a mechanically credible stationary working pose; complete runtime kinematics and production-cycle animation are outside this build. No animation performance claim.

Near: individual rivets, casting webs, bolt plates, shaft collars, chain links, tools, brick courses and grating. Medium: fewer fixings/tools and lower round segments. Far: retain hero shape, clear throat, support/load paths and ports. Budgets120k/65k/30k triangles,32 surfaces.

Verification: bounds, port positions and fronts, saved source reopen, LODs, material coverage, Godot prefix ladder throughG1, terrain contrast. Review opposing dies and shell opening, weight travel, bearings, hose connections, operator route and reverse face. Independent review after first renders per project reviewer workflow.

## Build corrections after first review

- Port amendment: mechanical input west [0,2], exhaust output east [3,0]; this separates input/output edges under current area rules. Parts/filler explicitly use slots0/2 at0.8/1.5m on the same conveyor column. Authoritative JSON, candidate spec and ladder agree.
- Pipe return uses y0.53m, above pressure at0.42m, and separate riserx2.11 (supplyx2.39); crossing pipes remain physically separate. Both remain below the material-transfer rails.
- Riveter has a flexible pendant at1.52m; upper/lower dies oppose one another through the top shell seam. Ram is a child of the jib group.
- Slew kingpin/sleeve connects fixed post to arm; bearing blocks now sit outside roller end faces; pump cylinders have feet and flywheel guard has fixed anchored supports.
- G1 rollers retain shared raw black iron. Shell uses a scoped lighter wrought-plate map, rounded rivet heads and cast-edge fillets. No new image generation.
