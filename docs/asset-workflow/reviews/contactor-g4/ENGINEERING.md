# Contactor G4 · TL5 catalytic converter

Standalone appearance candidate built following the owner's request to proceed with G4 after discussing its overlap with the gas-reactor ladder. This authorises the visual direction; it does not settle catalogue consolidation or recipe balancing. G3 remains the approved previous asset.

## Upgrade and layout

The plot remains 6×6m and the height envelope is 11.8m. All five G3 port IDs, marker positions and directions are preserved: west gas in and east gas out at 0.45m; south liquid in and north-west liquid out at 0.65m; north-centre heat in at 1.05m. The heat good is the current `medium_heat`, not the legacy generic `heat`. Recipe-specific thermal duty remains separate.

The main shell is 1.6m diameter at (x=1,z=-0.6), with a dry skirt below 2.4m, barrel to 10.3m and a formed green head to about 10.8m. The hatch and davit remain inside 11.8m. The shared 0.35m FineConcrete foundation has local recesses to clear the unchanged low gas connections. The brief's uniformly thicker slab would obstruct those pipes.

Seven alternating stair flights lead to galleries at 4.19, 7.39 and 10.59m. Front-facing inspection windows at 4.95 and 7.91m are deliberately brought out from behind the stair flights. The galleries are cut around the vessel; braces connect them to the stair structure and shell. The instrument cabinet occupies the clear ground bay beneath the return flight rather than the first stair entrance.

## Process geometry

Feed passes through the exchanger tube side, the north preheater coil and an overhead riser, then downward through the two beds. Converted gas exits the bottom pressure head into the exchanger shell side, crosses the knock-out and reaches the existing east outlet. The fixed inlet/output circuits are separate meshes checked against each other. The heater approach has a bored casing entry, internal diameter transitions and a roof penetration.

The catalyst beds occupy 3.2–5.2m and 6.4–8.0m. Open support grids, hold-down wires and an interbed quench/mixer suggest their functions. The beds themselves are bulk-volume proxies with enlarged surface extrudates: they are not millions of literal 4mm particles or a porous-flow simulation. The viewing windows and internal readability cues are stylised pressure-vessel features for the game.

[Topsoe's reactor internals overview](https://www.topsoe.com/conventional-fuels/reactor-internals-overview) supports the distinction between inlet distribution, catalyst support, interbed mixing and outlet collection. Its [collect–mix–distribute description](https://www.topsoe.com/solutions/technologies/equipment-and-spare-parts/collect-mix-distribute-system) describes gas quench; it does not establish that every catalyst or gas conversion tolerates this brief's liquid-quench connection. Liquid quench, catalyst type and allowable chemistry must be recipe-specific.

The south liquid port now supplies quench/start-up wash, with its legacy name retained. The liquid outlet receives knock-out condensate only. The capped catalyst unloading passage has a separate penetration through the bottom pressure head and a blind flange; it is not joined to the gas outlet or liquid waste pipe. Catalyst change remains an offline maintenance event, not a transported liquid good.

The north heat throat is at the preheater. It represents an internal heat interface, not a buildable heat pipe. Temperature, heat exchanger duty, condensation, catalyst deactivation and recipe conversion are not simulated. Preserved markers do not by themselves validate the neighbouring burner footprint and spent-pipe routing raised in the earlier briefs.

## Shared materials and details

Satin steel shell, working steel pipes, polished fittings, dark alloy supports, clean chemistry-green enamel, sheet-grey casing and cabinet, shared FineConcrete, safety-yellow rails, teal indicators and amber beacon. The catalyst ceramic uses a simple rough, nonmetallic neutral material with no new texture images. Existing material textures and style roles are reused.

The shared binder defaults to opaque materials, so this builder explicitly applies the existing glass token's transparency for the inspection panes and cabinet. Teal and amber emission are set on the staged materials; source G3 is unchanged. Runtime checks verify that glass remains transparent and teal remains emissive after import and factory configuration. Curved surfaces have their split normals restored after booleans.

## Validation, provenance and scope

All LODs are checked for bounds and UV/weathering data. Targeted mesh intersection checks cover main process pipes and the separate catalyst maintenance passage against the shell, bottom head, stairs, galleries, foundation, exchanger saddles and heater enclosure, plus pipe-to-pipe intersections. Fitted connections are intentional; this is not an exhaustive safety or pressure-vessel certification.

Godot checks the five ports in four rotations, compares all five positions to approved G3, validates named groups and imported bounds, and renders the asset under ordinary game lighting. Blender supplies additional reflection-environment captures. Geometry counts, surfaces, draw-call delta and scene-frame measurements are reported separately; frame timing includes the scene and vsync and is not isolated GPU cost.

The named QuenchValve, GasControlValve and CatalystDavit groups have pivots but no working animation is claimed. No live catalogue, gameplay simulation or approved asset is replaced. The generic process-column slot enclosure remains a separate asset contract, not an automatic miniature of this vessel.

This is parent-author review, not an independent agent review. Source/output/texture/tool-version hashes accompany the artifact. Tokens are unavailable and recorded as null. No child agents or image API calls were used.

## Guardrail correction pass

The guardrail audit revises this staged geometry: see http://127.0.0.1:8734/contactor-guardrails/REVIEW.md. Earlier approval JSON continues to identify the original approved artifact by hash, not this revision. Shared access_guards.py supplies supported posts, top/mid rails, toe boards and explicit static closed ladder gates. Every helper post is ray-checked against an actual deck mesh. Extra captures cover every landing level. Gates are not animated or a certified safety system.
