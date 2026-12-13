# Joining G4 · Vacuum brazing — concept brief

Status: prepared; concept generation count awaiting owner agreement. TL5; footprint 8 × 6 m (4 × 3 game tiles); maximum height 6.5 m.

## Purpose and mechanism

Joins without melting the parent metal at all. Cleaned parts arrive west and braze filler arrives on the upper lane of the same west bank, are assembled with preforms or paste, loaded into a vacuum furnace and taken above the filler's melting point so it wicks into every joint at once, then gas-quenched and sent east, with the stripped fixtures and spent jigs leaving south as waste metal. Makes the same goods as the rungs below, but joints that nothing else can make: honeycomb panels, plate-fin heat exchangers, thin-wall high-temperature alloy work and the many-jointed assemblies an arc could never reach.

A horizontal vacuum brazing furnace of the Ipsen and Seco/Warwick pattern from about 1990: a water-jacketed stainless chamber with a bolted dished door, a molybdenum hot zone, a pumping stack of rotary-vane, booster and diffusion pumps, a gas-quench blower with a heat exchanger, a load car on rails, and an ultrasonic clean and bake-out station in front of it. References: Ipsen International vacuum furnaces, Kleve and Rockford; Seco/Warwick vacuum brazing furnaces; the AWS Brazing Handbook, vacuum and controlled-atmosphere brazing.

## Composition

The vacuum chamber lying east-west across the middle of the pad: a water-jacketed stainless cylinder 1.8 m across and 2.8 m long on a fabricated saddle, its dished door swung fully open on a hinge arm to the west so the molybdenum hot zone and the load car's work basket show down the bore at the south-west camera.

The quench gas riser and beacon mast at the north-east: the quench blower and its finned heat exchanger stacked on a stainless frame with a 0.5 m riser to 5.40 m, and a mast above carrying the three-lens stack light and a 2.0 m vertical LED strip, top at 6.50 m.

## Engineering and owner-detail requirements

Keep the chamber horizontal with a fully readable circular door and hot-zone bore. Separate the westward load-car rails, door hinge sweep, robot work envelope and west inlet. Internal layout may move to fit, without changing external ports. Quench pipe leaves a real chamber nozzle, passes blower/exchanger, rises on braced supports and returns through a continuous elbow/drop to another real nozzle. No pipe ending above or inside empty space. Make this visually distinct from Press G4 by the horizontal chamber, open door, load basket and vacuum pumping train. Restrained modern TL5, stainless machinery, orange shroud and robot, grey cabinets, black antislip service plates, small teal status lamps, limited yellow safety details. One small recipe display only; no white floor expanse.

Controls at adult reach; preserve a continuous usable access route, supported machines, clear door/motion sweeps and direct ladder-to-platform exits. All pipe branches use real tees/elbows, coaxial flanges and surface nozzles. Neutral daylight; roughness variation in dark iron; manufacturing orange #b8611b replaces legacy blue/burgundy paint labels. No roof, attached neighbouring modules, decorative screens, loose external cables or unexplained tanks.

## Exact ports (existing contract, tile offsets)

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

- Pad, furnace saddle and load-car rails: concrete raft 7.6 x 5.6 x 0.35 m with a fabricated stainless saddle 2.4 x 1.4 x 0.9 m under the chamber, two load-car rails running 2.6 m west out of the door line, and a marked pallet lane along the west edge
- Vacuum chamber, jacket and dished door: a stainless cylinder 1.8 m across and 2.8 m long with a welded water jacket and nozzle ring, a dished door 1.8 m across with a clamp ring and an elastomer seal on a 1.4 m hinge arm, two 0.25 m sight ports with shutters, a thermocouple gland cluster and a painted shroud over the top of the shell
- Hot zone, elements and load car: a molybdenum element hot zone 1.1 m across and 1.8 m long in a graphite insulation shell with reflector shields, and a load car 1.2 x 0.9 x 0.4 m on the rails carrying a stacked work basket of assembled parts and their fixtures
- Pumping stack and vacuum manifold: a rotary-vane backing pump 1.0 m long, a roots booster and a diffusion pump on a stainless frame 1.6 x 0.9 x 1.6 m, a 0.25 m manifold with two gate valves and a foreline trap, a gauge head cluster of dial vacuum gauges at 1.4 m, and an oil-mist filter on the backing pump discharge
- Quench blower, heat exchanger and gas rack: a 0.9 m centrifugal blower with a motor under a light casing on a stainless frame, a finned water-cooled heat exchanger 1.2 x 0.9 x 1.0 m above it, a separately supported 0.5 m insulated quench riser to 5.40 m, then a continuous return bend descending to the actual upper chamber-wall nozzle at 2.55 m; a separate hot-return leg connects the chamber to the exchanger and blower, four 0.25 m gas storage tubes racked beside them with a colour-banded manifold and a relief head, and a mast above carrying a three-lens stack light and a vertical LED strip
- Ultrasonic clean and bake-out station with heat throat: a stainless ultrasonic tank 1.2 x 0.7 x 0.8 m with a basket hoist and a rinse tank beside it, a bake-out oven 1.2 x 0.9 x 1.2 m with a glazed door and a thermocouple head above them, and a 0.60 m square refractory throat from the north port at 1.05 m into the oven's north wall with a motorised damper and a hand override at 1.20 m
- Braze preform and paste station: a stainless bench 1.6 x 0.8 m at 0.90 m with a paste dispenser on a small jointed arm, trays of ring and foil preforms in labelled bins, a fixture rack of graphite and stainless jigs, and a feed chute from the bank's upper lane to the bins
- Robot load arm and in-feed conveyor: a six-axis arm with a 1.6 m reach on a 0.8 m pedestal with an orange finish and a soft two-finger gripper, and a slat in-feed conveyor 2.4 x 0.8 m at 0.80 m with a stop and a part-present sensor, fed from a west conveyor bank of two spaced lanes 0.9 m apart at 0.80 and 1.50 m whose upper lane runs on to the preform bins
- Vent and pump-exhaust duct: a 0.30 m stainless duct from a hood over the bake-out oven door and a branch off the oil-mist filter on the backing pump, rising to 3.20 m with a small fan casing and a blast gate at each branch, then east along the north edge to a flanged duct mouth at the port
- Guard glazing, LED strips and cabinet row: glazed guard panels 2.1 m tall in a stainless frame round the robot envelope and the rail ends with LED strips in the head rail, one light-curtain post pair at the conveyor opening, and three light grey cabinets 0.8 x 0.6 x 2.0 m with louvred doors, a lamp cluster and a small recipe panel at 1.5 m
- Out-feed table, leak-test bench and fixture-strip chute: a stainless out-feed table 1.6 x 1.0 m at 0.80 m with a fan hood, a leak-test bench with a small helium sniffer head and a manifold of test caps on a jointed arm, a stillage 1.2 x 0.8 m of part trays, and a strip station with a grating and a covered chute 0.50 m wide at 35 degrees running 1.2 m south-east to the south port mouth at 0.80 m with a slide gate

## Motion and rendering

[{"name": "ChamberDoor", "pivot": "hinge arm post at the west end of the saddle, 1.75 m", "motion": "swings the dished door through 100 degrees clear of the bore at the start and end of a cycle, then the clamp ring turns to lock it"}, {"name": "LoadCar", "pivot": "car axles on the two west rails", "motion": "runs 2.6 m west out of the bore and back, carrying the basket"}, {"name": "RobotArm", "pivot": "base yaw axis on the pedestal at x -1.8 m, 0.8 m", "motion": "swings between conveyor, clean tanks, bake-out oven, preform bench and basket, one part at a time"}, {"name": "QuenchBlower", "pivot": "blower impeller axis at 1.3 m on the north-east frame", "motion": "spins hard for the few minutes of the quench, then stops; the riser ticks as it cools"}, {"name": "PumpStack", "pivot": "backing pump crank axis at 0.5 m", "motion": "runs through pump-down and holds through the cycle, with the gate valves visibly thrown between stages"}]

Concept is a posed design reference, not animation certification. Preserve separate mechanisms when modelling. Use shared candidate-kit LOD/material budgets; validate geometry, ports, source reopening, terrain contrast ≥0.10 and adjacent silhouette difference ≥20% before promotion.

## Request scope

One built-in image-generation request, default quality, landscape composition. No API key, CLI calls or reference-image uploads. Full object in elevated south-west three-quarter view, plain neutral background, no labels or people. No automatic retries. Concept approval precedes modelling; final renders precede installation.
