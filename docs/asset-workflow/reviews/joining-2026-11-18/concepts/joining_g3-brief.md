# Joining G3 · Arc welding — concept brief

Status: prepared; concept generation count awaiting owner agreement. TL3; footprint 8 × 6 m (4 × 3 game tiles); maximum height 6.0 m.

## Purpose and mechanism

Joins with an electric arc instead of a fire. Plate, section and pipe arrive west and electrodes and flux arrive on the upper lane of the same west bank, a shell is turned on a positioner under a boom-mounted arc head or welded by hand in the bay, and the finished assembly leaves east through a preheat and stress-relief oven when the section needs it. Makes the same goods as the rungs below - Vessel, Frame, Piping, Parts - but continuously and in any position, which is what a welded pressure vessel, a plate girder and a pipeline all need.

A welding shop of about 1930-1940: rotary motor-generator welding sets on wheels, coated stick electrodes in a drying oven, a headstock-and-tailstock positioner, a column-and-boom manipulator carrying a submerged-arc head and flux hopper, canvas screens and a fume hood over each bay. References: Lincoln Electric motor-generator welding sets, Cleveland, Ohio; the Procedure Handbook of Arc Welding (Lincoln Electric Foundation, from 1933); Union Melt submerged-arc welding, introduced between 1935 and 1940 and taken up on pressure-vessel and shipyard seams.

## Composition

The welding positioner with a shell on it: a 1.6 m cast headstock with a 1.2 m faceplate and jaws, a tailstock centre 2.4 m away on a rail, and between them a riveted-looking plate shell 1.1 m across turning slowly with an arc burning at its seam - set on the work line just south of centre, faceplate to the west so the seam faces the south-west camera.

The column-and-boom manipulator at the north-east: a 0.45 m box column 5.2 m tall on a base plate with a 2.6 m boom carrying the submerged-arc head, the flux hopper and a small operator basket, the column head at 5.80 m.

## Engineering and owner-detail requirements

Show a vessel shell on a headstock/positioner and tailstock under a column-and-boom welding head. This is the actual workpiece, not another process tank. The flux-fed seam head is submerged-arc: no large exposed lightning effect under the flux. Keep the separate hand-welding bay screened. Add direct ladder access to the small service basket, with an aligned top exit and opening. Cable reels and connected leads are internal; do not invent an external electric port.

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

- Pad, positioner foundation and cable trench: concrete raft 7.6 x 5.6 x 0.35 m with a 1.8 m square thickened block under the positioner headstock and a 1.4 m square block under the column, a tailstock rail 3.0 m long let into the slab, and a covered cable trench 0.3 m wide running east and west between the welding sets and the machines they feed, so no cable run reaches a pad edge
- Welding positioner: a cast headstock 1.6 x 1.0 x 1.3 m with a geared table, a 1.2 m faceplate with four jaws and a tilt trunnion through 135 degrees, a matching tailstock on a 3.0 m rail with a screw centre, a foot-switch pendant on a flexible lead, and an earth clamp braid to the faceplate
- Column-and-boom manipulator: a 0.45 m box column 5.2 m tall on a base plate with a rack-and-pinion carriage, a 2.6 m boom with a travelling arc head, a 0.45 m flux hopper with a recovery tube, a small basket 0.8 x 0.7 m with a rail at 2.4 m, and a painted cap over the column head
- Motor-generator welding sets and cable reels: three wheeled motor-generator sets 1.2 x 0.7 x 1.0 m with louvred ends, a current dial and a lifting bail each, a bank of three cable reels on a stand with heavy black welding leads and electrode holders, and a black cable run from the trench to each set
- Electrode oven, flux hopper and filler rack: a small electrode drying oven 0.7 x 0.6 x 1.2 m with a thermometer and a cable on cleats, a 0.9 m flux hopper on legs under a feed chute from the bank's upper lane, with a scoop, and a rack of coiled welding wire and filler rod 1.6 x 0.5 x 1.6 m
- Preheat and stress-relief oven with heat throat: a steel-cased refractory oven 1.8 x 1.4 x 1.8 m on a low stand with a hinged door and a thermocouple head, a roller floor so a piece runs straight in from the bed, and a 0.60 m square refractory throat from the north port at 1.05 m into the north wall with a damper lever at 1.20 m
- Fume hoods, flexible arms and exhaust duct: two 0.5 m fume hoods on articulated arms 2.4 m long over the positioner and the hand bay, joined into a 0.45 m sheet duct that rises to 3.20 m and runs east along the north edge to a flanged duct mouth at the port, with a fan casing, a blast gate at each hood and a painted duct shell
- Screens, curtains and the hand welding bay: four folding screens 1.8 x 2.0 m of dark canvas on tubular frames on castors, a welding bench 1.8 x 0.9 m at 0.85 m with a cast top, a clamping jig and an earth clamp, a stool, and a helmet and glove rack
- Roller beds and out table: a west conveyor bank of two spaced roller lanes 0.9 m apart at 0.80 and 1.50 m - the lower lane feeding an in roller bed 2.2 x 0.80 m at 0.80 m with a stop bar lined up on the oven door, the upper lane feeding the electrode oven and flux hopper, a pair of adjustable idler trestles, and an out roller bed 1.8 x 0.80 m with a steel stillage of part trays
- Chipping bench, slag hopper and scrap chute: a cast bench 1.4 x 0.7 m at 0.90 m with a chipping hammer, wire brushes and a 0.6 x 0.5 m slag hopper let into the bench top over a grating at 1.20 m, a stub rack for electrode ends tipping into the same hopper, a covered chute 0.50 m wide at 35 degrees from its 0.25 m outlet to the south port mouth at 0.80 m with a slide gate, and a straightedge and weld gauge board on the wall bracket with a drop light over it

## Motion and rendering

[{"name": "PositionerFaceplate", "pivot": "faceplate axis at 1.20 m, running east-west through the headstock", "motion": "turns slowly and steadily while a circumferential seam is welded, then tilts on the trunnion between seams"}, {"name": "BoomCarriage", "pivot": "rack-and-pinion carriage on the column at 2.2-3.6 m", "motion": "raises and lowers the boom to set the arc head over the seam, then holds still while the work turns"}, {"name": "ArcHead", "pivot": "head slide at the boom nose", "motion": "tracks 0.4 m along the boom as it follows a longitudinal seam, feeding wire and laying flux ahead of itself"}, {"name": "FumeArms", "pivot": "two articulated arm shoulders on their stands at 1.8 m", "motion": "are dragged into position by hand and stay where they are put"}, {"name": "Tailstock", "pivot": "slides east-west on the 3.0 m rail at 1.20 m", "motion": "runs out to take work of different lengths between centres"}]

Concept is a posed design reference, not animation certification. Preserve separate mechanisms when modelling. Use shared candidate-kit LOD/material budgets; validate geometry, ports, source reopening, terrain contrast ≥0.10 and adjacent silhouette difference ≥20% before promotion.

## Request scope

One built-in image-generation request, default quality, landscape composition. No API key, CLI calls or reference-image uploads. Full object in elevated south-west three-quarter view, plain neutral background, no labels or people. No automatic retries. Concept approval precedes modelling; final renders precede installation.
