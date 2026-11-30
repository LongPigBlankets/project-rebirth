# Joining G1 · Riveting — concept brief

Status: concept approved for modelling; G1 v7 built and validated, awaiting owner model review. TL2; footprint 8 × 6 m (4 × 3 game tiles); maximum height 4.5 m.

## Purpose and mechanism

Turns loose plate, sections and pipe into one object. Parts and rivets arrive west on the two lanes of one conveyor bank, a rivet is brought to a red heat in the hearth, driven while hot by a suspended hydraulic riveter and pulls the joint tight as it cools; the finished shell, girder or frame leaves east. Makes Vessel shells, Frame work and Piping assemblies, and is what turns Sheet from a Rolling Mill into a boiler, a tank or a bridge member.

A hydraulic riveting plant after R. H. Tweddell's 1865 system: a pumping engine and a weighted accumulator feeding a portable 'bear' riveter suspended on a chain from a slewing jib, with a rivet hearth, a holder-up and a caulking gang. References: R. H. Tweddell's portable hydraulic riveters and accumulators, built by Fielding and Platt, Gloucester, from 1865; William Fairbairn's riveting machine (Manchester, 1837) and his Useful Information for Engineers on riveted seams; the riveting gangs of the Forth Bridge, 1883-1890.

## Composition

The bear riveter and the work under it: a 2.6 m cast-iron C-frame weighing two tonnes, hung nose-down on a chain from a slewing jib and hovering over a riveted shell held on the trestle rollers at the centre of the pad, its hydraulic cylinder and the closing die facing the south-west camera.

The weighted accumulator at the north-west: a 0.12 m ram in a 0.35 m casing under a cylindrical weight case 1.1 m across and 2.2 m deep of stacked cast-iron rings - about twelve tonnes, which is what makes 104 bar on a ram that size - riding between two guide standards to a crosshead at 4.40 m. The far-zoom cue, and the one thing on the pad that rises and falls all day.

## Engineering and owner-detail requirements

Separate the accumulator and its full vertical travel from the hearth and flue; their old north-west descriptions overlap. Reposition internal supports within the same pad, retain boundary ports. Show the hanging C-riveter actually straddling a plate seam, with opposed dies and hydraulic hose connected to its cylinder. Leave a clear operator route and jib working envelope. Conveyor lanes use bare black iron rollers/bars, no leather or rubber conveyor surface. Material detail should match the approved Press G1: cast feet, rivets, braces, pins, oil cups, tool racks and a functional orange hood.

Controls at adult reach; preserve a continuous usable access route, supported machines, clear door/motion sweeps and direct ladder-to-platform exits. All pipe branches use real tees/elbows, coaxial flanges and surface nozzles. Neutral daylight; roughness variation in dark iron; manufacturing orange #b8611b replaces legacy blue/burgundy paint labels. No roof, attached neighbouring modules, decorative screens, loose external cables or unexplained tanks.

## Original concept ports (historical; superseded)

The build follows the corrected authoritative `forming_a.json` and `tools/candidates/joining.json`: mechanical input west [0,2], exhaust output east [3,0], explicit stacked feed slots 0/2. The original concept payload below is preserved as history.

### Original port payload

```json
{
  "ports": [
    {
      "id": "heat_in",
      "offset": [
        0,
        0
      ],
      "direction": "north",
      "kind": "in",
      "transport_class": "heat",
      "height": 1.05,
      "carries": []
    },
    {
      "id": "mechanical_in",
      "offset": [
        1,
        2
      ],
      "direction": "south",
      "kind": "in",
      "transport_class": "mechanical",
      "height": 1.05,
      "carries": [
        "mechanical_power"
      ]
    },
    {
      "id": "exhaust_out",
      "offset": [
        3,
        0
      ],
      "direction": "north",
      "kind": "out",
      "transport_class": "exhaust",
      "height": 3.2,
      "carries": [
        "new:flue_gas"
      ]
    },
    {
      "id": "assembly_out",
      "offset": [
        3,
        1
      ],
      "direction": "east",
      "kind": "out",
      "transport_class": "palletized",
      "height": 0.8,
      "carries": [
        "vessel",
        "frame",
        "piping",
        "parts",
        "steel_parts"
      ]
    },
    {
      "id": "scrap_out",
      "offset": [
        3,
        2
      ],
      "direction": "south",
      "kind": "out",
      "transport_class": "bulk",
      "height": 0.8,
      "carries": [
        "waste_metal",
        "scrap"
      ]
    }
  ],
  "port_areas": [
    {
      "id": "parts_area",
      "kind": "in",
      "area": "conveyor",
      "offset": [
        0,
        1
      ],
      "direction": "west",
      "connections": [
        {
          "id": "parts_in",
          "transport_class": "palletized",
          "carries": [
            "sheet",
            "frame",
            "piping",
            "steel_parts",
            "iron_parts"
          ]
        },
        {
          "id": "filler_in",
          "transport_class": "palletized",
          "carries": [
            "fastener",
            "wire",
            "flux"
          ]
        }
      ]
    }
  ]
}
```

## Required assemblies

- Pad, riveting trestle and turning rollers: concrete raft 7.6 x 5.6 x 0.30 m with a riveting trestle of four cast standards 1.1 m tall carrying two pairs of 0.35 m turning rollers 2.4 m apart, and two adjustable screw jacks for girder work
- Rivet hearth and heat throat: a brick hearth 1.6 x 1.2 x 1.0 m with a refractory bed and a raking tool, an iron front plate with a brass blast cock and a brass-cased draught gauge at 1.30 m, and a 0.60 m square refractory throat from the north port at 1.05 m into the north side of the hearth with a sliding damper on a lever at 1.20 m
- Fume hood, flue and exhaust duct: a sheet-iron hood 2.0 x 1.6 m over the hearth tapering from 2.0 m into a 0.45 m riveted flue that turns east at 3.20 m and runs along the north edge to a flanged duct mouth at the port, with a hand damper and a soot door at 1.6 m
- Hydraulic riveter and jib post: a cast-iron C-frame 2.6 m from throat to nose with a 0.18 m hydraulic cylinder, a closing die and a fixed dolly, hung nose-down on a chain block from a 0.20 m cast jib post 3.4 m tall with a 2.4 m slewing arm, a balance weight on the tail and a trigger lever on a flexible handle
- Pump, weighted accumulator and pressure main: a three-throw ram pump 1.2 x 0.8 m with a flywheel and brass oil cups, driven through a half coupling at the south port at 1.05 m, a cast bevel box and a 0.07 m shaft running 1.6 m west in two pedestals; a weighted accumulator with a 0.12 m ram in a 0.35 m casing under a cylindrical weight case 1.1 m across and 2.2 m deep of stacked cast-iron rings - about twelve tonnes, so about 104 bar on the ram and about 27 tonnes of closing force at the riveter's 0.18 m cylinder - riding between two guide standards to a crosshead at 4.40 m; a brass-cased pressure gauge and stop valve at 1.40 m, and a 0.05 m pressure main on low stands at 0.30 m running west and north round the pad edge clear of the roller bed, then up to a swivel joint and an armoured flexible hose at the jib post
- Rivet hopper, snap and dolly rack: a sheet-iron hopper 0.9 x 0.7 m taking the upper lane of the west conveyor bank over a sloping tray at 0.90 m feeding a rivet box beside the hearth, and an iron rack 1.6 x 0.4 x 1.6 m of snaps, cupping tools, holding-up dollies, drifts and rivet tongs
- Roller beds, stillage and out table: a west conveyor bank of two spaced roller lanes 0.9 m apart at 0.80 and 1.50 m - the lower lane feeding an in roller bed 2.0 x 0.80 m of 0.12 m rollers at 0.80 m with a stop bar, the upper lane feeding the rivet hopper, a timber stillage 1.4 x 1.0 m of plate and angle, and an out roller bed 2.0 x 0.80 m with a tipping lift to clear the trestle rollers
- Caulking and marking bench: a cast bench 2.0 x 0.7 m at 0.90 m with a parallel vice, a rack of caulking and fullering tools, a marking-off plate, trammels and a chalk line, and a water butt at its end with swabs
- Punching and stub hopper with scrap chute: a sheet-iron hopper 1.0 x 0.8 m under a cast grating beside the trestle falling to a 0.30 m outlet, then a covered chute 0.50 m wide at 35 degrees to the south port mouth at 0.80 m with a hand slide gate

## Motion and rendering

[{"name": "AccumulatorWeight", "pivot": "slides vertically between the two guide standards at the north-west", "motion": "rises 1.2 m as the pump charges and sinks as the riveter draws; it is the plant's pressure shown as a height"}, {"name": "RiveterRam", "pivot": "cylinder axis in the C-frame nose", "motion": "the die advances 0.06 m and dwells while a rivet is squeezed, about once every ten seconds"}, {"name": "JibArm", "pivot": "post collar bearings at 0.9 and 3.3 m", "motion": "slews through 240 degrees to carry the riveter along a seam"}, {"name": "TurningRollers", "pivot": "four roller axes at 1.10 m on the trestle", "motion": "turn under the shell when the gang rolls it round to the next seam"}, {"name": "PumpFlywheel", "pivot": "pump crankshaft axis at 0.75 m", "motion": "turns while the module has drive, faster when the accumulator has sunk"}]

Concept is a posed design reference, not animation certification. Preserve separate mechanisms when modelling. Use shared candidate-kit LOD/material budgets; validate geometry, ports, source reopening, terrain contrast ≥0.10 and adjacent silhouette difference ≥20% before promotion.

## Request scope

One built-in image-generation request, default quality, landscape composition. No API key, CLI calls or reference-image uploads. Full object in elevated south-west three-quarter view, plain neutral background, no labels or people. No automatic retries. Concept approval precedes modelling; final renders precede installation.
