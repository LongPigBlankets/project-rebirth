# Condenser G2 — electric condenser

This is the freestanding G2/TL4 appearance candidate from `modules-2/briefs/separation.json`, not the separate process-column jacket form. It replaces the passive rack silhouette with a two-pass shell-and-tube exchanger, secondary coolant chiller, reciprocating refrigeration skid, receiver and air-cooled condenser tower. No coolant-tank higher grade is included in this pass.

## Interfaces and upgrade conditions

- The footprint remains 3×3 tiles / 6×6 metres. Existing west gas inlet stays at 0.45 m; the south coolant dock stays at 0.65 m, with physical feed/return tubes at X ±0.16 m.
- The coolant pair still represents one logical connection, following the existing owner contract. The candidate authors the paired mouths explicitly; it does not flatten them into a central third pipe. Separate network return accounting remains future gameplay work.
- Added east gas outlet, north-west condensate outlet, and north electricity connection are explicit in both candidate and ladder JSON. The electricity connection is invisible utility hardware, not a fluid nozzle.
- G2 needs up to 6.8 m overhead clearance, electricity and free east/north connections. Same footprint does **not** establish an unconditional live-game upgrade. G1 retains its existing blanked endpoint until its functional process pass.
- This is a staged asset. No live replacement, recipe, refrigeration energy balance, construction cost, research unlock or gameplay upgrade is introduced.

## Engineering decisions

Four circuits remain separate: process gas through the shell/mist separator; condensate through the collection pot and seal; secondary coolant through the chiller/pump and both west-bonnet ports; refrigerant through compressor → oil separator → air-cooled condenser → receiver → expansion valve → evaporator → compressor. The eastern exchanger head is blind. Fine capillary tubing terminates at the expansion valve and suction sensing bulb.

The shell has dished heads and concave plate saddles. The upper process shell and receiver, compressor casing, motor and fan cowl use chemistry forest-green enamel. Pressure surfaces use satin steel, structures use dark forged iron, cabinet coatings are matte, and insulated lines use their own lagging texture. Concrete uses the same FineConcrete maps and metre scale as other identified module foundations. No new texture set or unsupported exotic alloy was introduced.

The original seven-tread stair cannot rise 3.2 m in this footprint at a credible tread height. It is replaced by an attached fixed service ladder with 0.278 m rung pitch, a gated landing and shortened handholds ending about 0.55 m above the deck, following owner visual feedback. This is game geometry, not a certified plant access design.

Pipe bends use circular fillets and smooth cross-sections. Nozzle connections at the two west bonnet ports and the secondary chiller end covers have straight axial necks with visible flanges before the elbows. This avoids the tangent-entry geometry that appeared to cut through the dished covers. Coil tubes physically pass through the fins; the face and underside remain open for airflow.

The brief's implied cryogenic air-separation performance was removed: a conventional single-stage refrigeration skid does not become a liquid-nitrogen cold box by changing its coolant label. This model is scoped to subambient water/brine service. A higher cryogenic form requires a separate engineering brief.

## Review boundaries

Three articulated drive groups are present: Compressor, CondenserFan and CoolantPump. Fan tip and guard spacing, and coupling guard envelopes, are checked analytically. They do not establish working state animation, compressor unloaders, pump run-on, thermal simulation or a complete motion sweep.

Pipe/body intersection checks distinguish intended nozzle penetrations, valve connections and support contact from unintended structural crossings. Render review remains required: a mesh intersection report cannot certify an entire pressure system or catch every contained volume. All production attempts and repairs are retained in staging; agent token counts are unavailable and must not be represented as zero.

## Engineering references

- [Alfa Laval shell-and-tube condensers](https://www.alfalaval.com/en-CA/products/heat-transfer/tubular-heat-exchangers/Shell-and-tube-condenser/): exchanger arrangement and multi-pass water-side layouts.
- [FRICK compressor packages](https://www.johnsoncontrols.com/industrial-refrigeration/frick-compressor-packages): refrigeration package component roles.
- [FRICK refrigeration receivers](https://www.johnsoncontrols.com/industrial-refrigeration/frick-vessels/refrigeration-receivers): liquid receiver function.
- [FRICK condensers and evaporators](https://www.johnsoncontrols.com/industrial-refrigeration/frick-condensers-and-evaporators): separate heat-rejection and evaporating equipment.

These support the component/function choices. The compact arrangement, service-platform placement and detailed pipe routing are authored engineering interpretations for the game's fixed footprint, not copied manufacturer drawings.
