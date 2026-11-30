# G4 pipe variations — approved and installed

The complete shared route family now has SatinSteel precision-alloy bodies, chamfered flanges, machined necks, lands and washers, regular narrow welds and three uniformly spaced black collars per section. G2 and G3 outputs remain preserved. No new concept generation: the previously reviewed G4 joint sample is the reference.

Support revision: 160mm regular columns and 250mm bridge columns, thicker diagonal members, closed triangular frames extending above the pipes and enclosing full circular bearing collars with three radial braces, heavier rack posts and triangular riser ties. Previous renders remain archived under review-v1 and review-v3. Centreline heights and bridge headroom remain unchanged. Enclosing frames extend roughly 0.44–0.47m above the pipe centreline; the 5m tier has an overall height up to 5.48m.

## Geometry

36 G4 components/scenarios plus five legacy comparison coupons. Three LODs on standalone components, with editable source collections in `pipe_g4_sources.blend`. All G3 ports, path positions, bores, bank rows and clearances match exactly. Support tiers remain 1–5m; the bridge retains 5m clear width and 4.5m headroom.

Collars sit at quarter arc-length positions on each route. Tee/cross arms each have three; the valve has three per inlet/outlet run, with its body and handwheel left clear. Full circular support collars have a central relief with outer bearing lands, so rib collars do not penetrate the seat and the bare pipe remains supported. G4 details tests inspect the exported collars, actual flange chamfer and relief clearance.

Painted directional contents bands and paired gas identifiers remain. Gas-band gaps use the actual alloy colour/texture/roughness/metallic response. The rib can cross a colour ring physically; the wider identification and arrow remain visible on either side. No additional white outline or emissive surface markings.

## Verification

Exported geometry, contract comparison, runtime contents and G4 detail checks pass. Godot provides 78 captures including forward/reverse routes, 48 fluid identifiers, underground shared visuals and three LOD scales. Blender supplies front/reverse branching renders using the shared finish lighting.

Visual review covers branch junctions, supported heights, bank spacing, upright feed and bridge. Intended contacts are pipe/saddle bearing lands, weld collars and structural member joints. This is not an all-pairs collision proof or structural certification. The open-state valve is static; flow, shutoff animation, placement and service compatibility are separate work.

Owner approved and installed as grade 4 in the runtime visual library. Earlier grades remain intact. See installation.json for runtime and actual game-map checks; routed transport gameplay remains separate.
