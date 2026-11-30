# Joining G2 · Forge welding — concept brief

Status: approved for modelling, 18 November 2026. TL2; footprint 8 × 6 m (4 × 3 game tiles); maximum height 5.5 m.

## Purpose and mechanism

Makes two pieces into one instead of fastening them together. Bar, section and pipe arrive west and flux arrives on the upper lane of the same west bank, scarfed ends are brought to a welding heat in a twin hearth and closed under a lever hammer, and the joined work leaves east. Makes the same goods as G1 - Vessel, Frame, Piping, Parts - but with joints that have the section of the parent bar, which is what chain, anchor, hook and pressure pipe work needs.

The welding hearths and alligator (crocodile) lever hammers of the wrought-iron, chain and anchor trades, 1840-1880: a scarf is brought to a welding heat in a hooded hearth with sand or borax flux, and closed under a hinged top jaw driven by a crank off the shop shaft. References: the chain and anchor shops of Cradley Heath and Netherton in the Black Country, and the proving-house practice that went with them; Henry Burden's rotary squeezer, Troy, New York (1840s), for the same welding-by-pressure idea at scale; John Percy, Metallurgy: Iron and Steel (1864), on welding heats and fluxes.

## Composition

The alligator lever hammer, standing on its own anvil block east of centre: a cast frame 1.6 x 1.2 x 1.6 m carrying a hinged top jaw 2.2 m long on a heavy pivot, reaching west over a fixed bottom die, worked by a connecting rod off a crank on a 1.4 m flywheel - about four tonnes of machine bolted to the pad, turned so the bite of the jaw and the throw of the crank both read to the south-west camera.

The brick flue and relief stack over the hearth hood: a 0.8 m square brick flue rising from the hood at 2.6 m on the twin hearth block - the supporting mass, not the hero - branching east into the exhaust duct at 3.20 m and carrying on as a damped relief stack to an iron cap at 5.40 m.

## Engineering and owner-detail requirements

Make the low long hinged alligator jaw, its rear pivot and connected crank visible. Distinguish it from Press G1 helve and Press G2 vertical drop hammer. A small scarfed chain link/bar at the die explains joining. Twin hearths and a tall brick chimney support the composition. Keep bare iron conveyor rollers/bars. Any leather is a historically appropriate transmission drive belt only, never a conveying surface. Guard the drive while leaving the lever readable.

Controls at adult reach; preserve a continuous usable access route, supported machines, clear door/motion sweeps and direct ladder-to-platform exits. All pipe branches use real tees/elbows, coaxial flanges and surface nozzles. Neutral daylight; roughness variation in dark iron; manufacturing orange #b8611b replaces legacy blue/burgundy paint labels. No roof, attached neighbouring modules, decorative screens, loose external cables or unexplained tanks.

## Original concept ports (historical)

The corrected authoritative forming_a.json and tools/candidates/joining.json govern the build. The original payload below is retained as concept history.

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

- Pad, hearth foundation and anvil bases: concrete raft 7.6 x 5.6 x 0.30 m with a 3.0 x 2.2 m thickened footing under the hearth block and two oak-grillage anvil pits 0.9 m square, a sand-strewn working floor between them
- Twin welding hearths and heat throat: a brick block 2.6 x 1.8 x 1.5 m with two refractory hearths 0.8 x 0.6 m at 0.85 m, cast-iron front plates with brass blast cocks and a brass-cased draught gauge at 1.30 m, two flux boxes of sand and borax let into the block top, a rake and poker rack, and a 0.60 m square refractory throat dropping from the north port at 1.05 m into the block's north face and splitting into both hearth backs, with a sliding damper on a lever at 1.20 m
- Brick hood, flue and exhaust branch: an iron-framed brick hood 2.8 x 2.0 m over both mouths tapering from 2.0 m into a 0.8 m square brick flue, a 0.45 m iron branch turning east at 3.20 m along the north edge to a flanged duct mouth at the port, a hand damper at the branch and a soot door at 1.6 m, and the flue carrying on to an iron-capped relief stack at 5.40 m
- Alligator lever hammer and crank drive: a cast frame 1.6 x 1.2 x 1.6 m bolted down onto its own oak-grillage anvil block, carrying a hinged top jaw 2.2 m long on a heavy pivot pin over a fixed bottom die 0.5 x 0.3 m, driven by a connecting rod from a crank on a 1.4 m flywheel shaft in pedestal bearings with brass oil cups, a foot treadle clutch at 0.15 m, and a half coupling at the south port at 1.05 m into a bevel box, a countershaft and a 0.18 m leather belt to the flywheel
- Scarfing anvils, swage block, tong racks and cooling rack: two cast anvils 1.0 x 0.35 m with bicks on oak stumps at 0.75 m, a 0.45 m cube swage block on its stand, a hand-sledge and set rack, two racks of twenty long welding tongs each, sized to bar and link, an iron cooling rack 2.4 x 1.0 m of bars at 0.60 m with a sand tray beneath, and a riveted water butt 0.9 m across and 0.9 m tall with a swab and a dipper
- Flux bins and filler rack: two covered sheet-iron bins 0.8 x 0.6 x 0.8 m of sand and borax under a feed chute from the bank's upper lane, a scoop on a chain, and a sloping rack of filler bar and link stock 2.0 x 0.5 m
- Roller beds, turning trestle and out table: a west conveyor bank of two spaced roller lanes 0.9 m apart at 0.80 and 1.50 m - the lower lane feeding an in roller bed 2.0 x 0.80 m at 0.80 m with a stop bar, the upper lane feeding the flux bins, a pair of adjustable trestles with 0.30 m rollers at 0.85 m to carry long bar past the hammer, and an out roller bed 1.2 x 0.80 m with a timber stillage
- Proving lever and test block: a cast test block 1.0 x 0.6 x 0.7 m with two anchor pins, a 2.6 m proving lever on a fulcrum with a sliding weight and a brass-cased spring balance at 1.20 m, and a chalked tally board
- Scale, flux and scrap hopper with chute: a sheet-iron hopper 1.0 x 0.8 m under a cast grating between the hammer and the dressing anvil falling to a 0.30 m outlet, then a covered chute 0.50 m wide at 35 degrees to the south port mouth at 0.80 m with a hand slide gate

## Motion and rendering

[{"name": "HammerJaw", "pivot": "heavy pivot pin at the east end of the hammer at 1.15 m", "motion": "the hinged top jaw closes through about 12 degrees onto the bottom die and opens again, a few times per weld"}, {"name": "HammerFlywheel", "pivot": "flywheel shaft axis at 0.85 m, running east-west", "motion": "turns continuously while the module has drive; the crank and rod work the jaw when the treadle is down"}, {"name": "ProvingLever", "pivot": "fulcrum on the test block at 0.80 m", "motion": "swings down through about 20 degrees as the sliding weight is run out along it"}, {"name": "HoodDamper", "pivot": "damper spindle in the flue branch at 3.20 m", "motion": "swings between the exhaust branch and the relief stack"}]

Concept is a posed design reference, not animation certification. Preserve separate mechanisms when modelling. Use shared candidate-kit LOD/material budgets; validate geometry, ports, source reopening, terrain contrast ≥0.10 and adjacent silhouette difference ≥20% before promotion.

## Request scope

One built-in image-generation request, default quality, landscape composition. No API key, CLI calls or reference-image uploads. Full object in elevated south-west three-quarter view, plain neutral background, no labels or people. No automatic retries. Concept approval precedes modelling; final renders precede installation.

## Approved build engineering interpretation — 18 November 2026

Retain current authoritative west mechanical input and east exhaust output. Crank, jaw pivot and offset connecting-rod pins use parallel Z axes; the old X-axis flywheel prose is superseded. The scale-collection grate is elevated above the 0.80 m outlet, with a continuous descending chute. The high exhaust damper has a continuous linkage to a reachable hand lever. The complete hammer/anvil assembly spans approximately4.2 m to support the larger machine and meet measurable grade progression; the heavy jaw remains low and long. Separate articulated working-pose geometry, no full production-cycle claim.
