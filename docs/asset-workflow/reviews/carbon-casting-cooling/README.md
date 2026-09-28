# Carbon, casting and cooling review

Approved visual revisions archived with their Blender sources, GLBs, scoped contracts and review receipts. These remain staged candidates; this PR does not promote them into the gameplay catalog.

Open [index.html](index.html) for ladder rows and animation clips. See [artifacts.json](artifacts.json) for source/artifact hashes and [validation.md](validation.md) for checks and remaining integration gates.

## Carbon sources

| G1 · Carbon grinder | G2 · Pure carbon feeder |
| --- | --- |
| ![G1 · Carbon grinder](carbon_grinder/iso.png) | ![G2 · Pure carbon feeder](carbon_feeder_g2/iso.png) |

- **G1 · Carbon grinder:** Taller vat, lumpy feed, upward dust and a chute inlet. [Animation](carbon_grinder/animation.mp4).
- **G2 · Pure carbon feeder:** Enclosed grinding and classification, sealed duct connections and shared finishes.

## Casting

| G1 · Casting press | G2 · Casting carousel | G3 · Precision casting · TL5 |
| --- | --- | --- |
| ![G1 · Casting press](casting_press/iso.png) | ![G2 · Casting carousel](casting_mould_g2/iso.png) | ![G3 · Precision casting · TL5](casting_mould_g3/iso.png) |

- **G1 · Casting press:** Revised finishes, slower crane transfer and cable clearance. [Animation](casting_press/animation.mp4).
- **G2 · Casting carousel:** Fabricated extraction hood, detailed inlet duct and checked swept clearances. [Animation](casting_mould_g2/animation.mp4).
- **G3 · Precision casting · TL5:** Twin casting stations, gantry transfer and full-size roller handoff. [Animation](casting_mould_g3/animation.mp4).

## Cooling

| G1 · Spray cooling | G2 · Quench cell |
| --- | --- |
| ![G1 · Spray cooling](cooling_spray/iso.png) | ![G2 · Quench cell](cooling_g2/iso.png) |

- **G1 · Spray cooling:** Shared concrete, steel, iron and category finishes. [Animation](cooling_spray/animation.mp4).
- **G2 · Quench cell:** Separate oil/polymer baths and a recirculating rack wash; spray stops before lifting. [Animation](cooling_g2/animation.mp4).

## Scope and approval

This PR follows the asset work in #11 and targets `asset-pilot/pre-water-finishes`. It includes carbon G1–G2, casting G1–G3 and cooling G1–G2, their builders, scoped briefs, finish rules, animation support and review tools. The owner approved the latest Cooling G2 wash revision and requested this PR. Earlier approval records remain in the per-module review directories. Historical build manifests retain the status at build time; the Cooling G2 approval receipt identifies the exact approved v7 artifact.

No river simulation, water renderer, Forward+ setting, pipe work or gameplay catalog promotion is included in this change.
