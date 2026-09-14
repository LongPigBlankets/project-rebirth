# Ventilation — fresh industrial concept

Status: implemented as the default in-game model. See [Ventilation asset](../ventilation-asset.md) for Blender source, runtime integration, validation and rollback. The concept and prompts below remain the design history; the approved Heat Source is unchanged.

## Direction

A salvaged forge blower with a curved scroll-like casing, recessed intake, readable crank gearing, brick piers, an optional engine mounting bed and a riveted exhaust riser. Use oxidized black iron with localized rust and greasy bearing wear; no fantasy brass decoration or cube-based silhouette. Controls must remain proportional to the game's settler rig.

Real-world inspiration: [Science Museum portable forge with centrifugal fan](https://collection.sciencemuseumgroup.org.uk/objects/co45944/model-of-portable-forge) and [Fans & Blowers' explanation of scroll housings](https://fansandblowers.com/news/Fan-Housing-Volute-Explained). These inform the design direction, not an engineering validation of the generated machine.

## Runtime constraints for the eventual model

- Keep the existing 6×6 m footprint, less than 4 m height, and catalogue port coordinates.
- Keep the existing `VentilationCrank` pivot and `MountedEngine` visibility behavior.
- Preserve manual staffing, engine upgrade, airflow/exhaust gameplay and all recipe costs.
- Separate movable assemblies from the body; opaque shared materials and three renderer-managed LODs.
- Validate actual crank/gear/shaft alignment in Blender; do not trace invented mechanical connections blindly from the image.
- Check open duct mating, staff access, all rotations, construction visibility, engine-installed state and draw-call budget before replacing the runtime asset.

## Self-review

The first concept established the weathered material and curved machinery direction, but cropped the air outlet. A targeted framing edit was requested to show the whole module. The image is a visual target, not dimensionally verified CAD. The shaft layout, exhaust routing, scroll silhouette and crank clearance still need geometric review during Blender authoring. No independent reviewer score or production readiness is claimed.

## Image provenance

Skill: imagegen. Mode: built-in generation followed by a built-in framing edit. No reference to the existing in-game ventilation model was supplied to generation. The skill was used to explore realistic material and mechanical forms before committing to mesh construction.

Initial workspace image: `/Users/crisu/Documents/ChatGPT/Project Rebirth/ventilation-dream/previews/ventilation-concept-v1.png`.
Framing revision: `/Users/crisu/Documents/ChatGPT/Project Rebirth/ventilation-dream/previews/ventilation-concept-v2.png`.
Final workspace image: `/Users/crisu/Documents/ChatGPT/Project Rebirth/ventilation-dream/previews/ventilation-concept-v3-engine-slot.png`.

### Engine/motor slot revision

The user approved the overall concept and requested an explicit engine-or-motor slot connected to the gearing. This revision adds an empty adjustable mounting bay and an exposed drive coupling beside the existing gear train, retaining the hand crank. It is a built-in imagegen edit of v2, not an implementation of electric-motor gameplay. The image shows the intended interface; the future Blender asset must verify shaft alignment, gear engagement, engine envelopes and worker clearance geometrically.

Final edit prompt:

Use case: precise-object-edit.
Input image: edit target, the approved ventilation module concept.
Change only the power-drive attachment area on the right, keeping the entire blower casing, intake, left outlet, rear exhaust, brickwork, hand crank, weathered industrial materials, camera, soft lighting and neutral ground unchanged.
Add an unmistakable EMPTY engine-or-electric-motor installation SLOT immediately beside the existing gearing, in the foreground-right clear space: two parallel slotted steel mounting rails, four adjustable bolted mounting shoes, and a short exposed keyed drive shaft ending in a flanged coupling facing into the empty engine bay. The coupling MUST be visibly connected back to the actual existing gear train by a short shaft supported in bearings; not a decorative unattached pipe. Align the empty mounting bay so an engine or motor placed on it can connect its output shaft to that coupling. Leave ample open volume for a salvaged car engine or a smaller motor on an adapter plate. Keep the existing hand crank usable with clear space around its grip; do not put the new mounting rails directly under its standing/operator area. Rework/extend the current empty lower-right bed only as needed to make the bay and drivetrain visually clear, not enormous.
The slot remains empty: DO NOT install an engine or a motor. Add no text, labels, arrows, people, inset diagrams, other modules or watermarks. This is a realistic concept-art update, not a schematic. Preserve the full asset in frame with margins; landscape 3:2.

### Initial prompt

Use case: stylized-concept
Asset type: realistic 3D game building concept, NOT an in-game screenshot.
Primary request: Dream up a rudimentary industrial ventilation module for the survival settlement game Project Rebirth, from real-world forge blower and early industrial machinery inspiration. Do not reproduce any existing game model. Avoid box-built primitive-looking machinery.
Subject: A compact salvaged hand-driven centrifugal blower on two weathered brick piers and iron bearing rails. Dominant asymmetrical snail/scroll-shaped cast-iron housing, visibly curved in profile with radial stiffening ribs, irregular bolted perimeter seam, circular recessed intake grille. A tangential lower outlet tapers into one straight horizontal connection duct towards the left edge. Real readable geometry: air intake at the center, output at the periphery. Housing approximately 2 m across; entire module fits a 6 m square footprint and stays under 4 m high.
Drive: Waist-height human-operated hand crank with a 70 cm spoked flywheel and 3 cm thick wooden grip, on a bearing stand at the right side. Include actual connected step-up gears/shaft to the blower, partial guard and grease around bearings. Show an empty low engine mounting bed with slotted rails beside it, ready for an optional salvaged car engine; no engine installed in this first view. Do not duplicate a crank at a disconnected place. Keep obvious standing access beside crank.
Exhaust: one tall narrow soot-dark riveted exhaust riser behind the blower with an elbow ending in a short straight open horizontal connection stub to rear; restrained bracing and an inspection hatch. For this game this is a combined ventilation/exhaust module, not a standalone domestic fan.
Materials: near-black oxidized cast iron, worn edges subtly polished by use, localized brown rust at bolts rather than orange all over, oily staining around drive, ash and soot at exhaust, granular old red-brown brick piers with dirty mortar, dusty gravel footing. Believable salvage with repair patches, no shiny fantasy brass or steampunk ornament.
Composition: one large three-quarter elevated hero view, complete asset entirely inside frame on a restrained gray-brown ground plane fading into a warm neutral studio background. Blower casing, output duct, manual drive and rear stack all readable. No other steelworks modules, no characters, no modern electrical motor, no huge rectangular concrete slab, no smoke obscuring geometry, no collage or inset, no labels.
Lighting: physically grounded soft daylight with clear 3D contact shadows and enough fill to read black metal. Photorealistic PBR materials, production concept quality, coherent mechanical forms not cubes or toy-like low-poly. Landscape 3:2 image, no text or watermark.

### Framing edit prompt

Edit only the framing of this ventilation concept: pull the camera back about 18 percent and center the whole machine so the complete open end of its left-hand air outlet duct is visible with a generous margin, along with the full exhaust at top and crank at right. Keep the blower, all materials, weathering, gears, engine bed, lighting, background and their relative proportions unchanged. Extend the neutral ground and backdrop as needed. One single landscape image; no text, no people, no other machines. Do not cut any part off at an image edge.
