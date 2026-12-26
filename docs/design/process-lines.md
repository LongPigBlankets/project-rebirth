# Connected process orders

Select the order and assign one crew at the first machine. Align every listed pair of ports directly. Each grade range offers a choice. Each row uses one batch of inputs from shared supplies. A missing, disabled or occupied module pauses the line before it spends inputs.

G2 Mixers, Heating Containers, Heat Exchangers, Settling Tanks and Granulators run at twice the standard rate. A G1 machine in any of those five families limits the whole line to standard speed. Other module grades determine eligibility.

| Order | Select at | Required connections |
|---|---|---|
| Fuel Gas G2 · Gas plant | Continuous Flow Heating Container G1–G2 | Continuous Flow Heating Container G1–G2 (hot_out) ↔ Heat Exchanger G1–G2 (gas_in) |
| Fuel Gas G2 · Reform light fuel gas | Continuous Flow Heating Container G1–G2 | Continuous Flow Heating Container G1–G2 (hot_out) ↔ Heat Exchanger G1–G2 (gas_in) |
| Olefins G1 · Steam cracking | Continuous Flow Heating Container G1–G2 | Continuous Flow Heating Container G1–G2 (hot_out) ↔ Heat Exchanger G1–G2 (gas_in) |
| Olefins G2 · Ethane steam cracking and separation | Continuous Flow Heating Container G1–G2 | Continuous Flow Heating Container G1–G2 (hot_out) ↔ Heat Exchanger G1–G2 (gas_in)<br>Heat Exchanger G1–G2 (gas_out) ↔ Condenser G3 (gas_in)<br>Condenser G3 (gas_out) ↔ Process Column G1–G3 (gas_in) |
| Phosgene · Chemical plant | Gas Reactor G1–G3 | Gas Reactor G1–G3 (product_out) ↔ Contactor G1–G4 (gas_in) |
| Formaldehyde · Chemical plant | Gas Reactor G1–G3 | Gas Reactor G1–G3 (product_out) ↔ Heat Exchanger G1–G2 (gas_in)<br>Heat Exchanger G1–G2 (gas_out) ↔ Contactor G1–G4 (gas_in) |
| Acid G1 · Chemical plant | Process Column G1–G3 | Process Column G1–G3 (fraction_out) ↔ Mixer G2–G3 (feed_in) |
| Acid G2 · Contact process | Gas Reactor G1 | Gas Reactor G1 (product_out) ↔ Heat Exchanger G1–G2 (gas_in)<br>Heat Exchanger G1–G2 (gas_out) ↔ Contactor G1–G4 (gas_in) |
| Acid G3 · Acid works | Gas Reactor G1–G3 | Gas Reactor G1–G3 (product_out) ↔ Contactor G1–G4 (gas_in) |
| Acid G3 · Recover hydrochloric acid from mineral chlorides | Continuous Flow Heating Container G1–G2 | Continuous Flow Heating Container G1–G2 (hot_out) ↔ Contactor G1–G4 (gas_in) |
| Alkali G2 · Chemical plant | Mixer G2–G3 | Mixer G2–G3 (mix_out) ↔ Settling Tank G1–G2 (feed_in)<br>Settling Tank G1–G2 (clear_out) ↔ Granulator G1–G2 (slurry_in) |
| Alkali G3 · Chemical plant | Electrolyser G1–G3 | Electrolyser G1–G3 (liquor_out) ↔ Settling Tank G1–G2 (feed_in) |
| Alkali G3 · Press bauxite residue | Liquid Filter G2 | Liquid Filter G2 (filtrate_out) ↔ Settling Tank G1–G2 (feed_in) |
| Alkali G4 · Chemical plant | Process Column G1–G3 | Process Column G1–G3 (fraction_out) ↔ Granulator G1–G2 (slurry_in) |
| Fertiliser G2 · Compound mineral fertiliser | Granulator G1–G2 | Granulator G1–G2 (slurry_in) ↔ Mixer G2–G3 (mix_out) |
| Fertiliser G2 · Ammonium sulfate fertiliser | Granulator G1–G2 | Granulator G1–G2 (slurry_in) ↔ Mixer G2–G3 (mix_out) |
| Fertiliser G2 · Compound fertiliser from liquor | Granulator G1–G2 | Granulator G1–G2 (slurry_in) ↔ Mixer G2–G3 (mix_out) |
| Fertiliser G3 · Controlled-release fertiliser | Granulator G1–G2 | Granulator G1–G2 (slurry_in) ↔ Mixer G2–G3 (mix_out) |
| Thermoset Plastics G1 · Polymer plant | Mixer G2–G3 | Mixer G2–G3 (mix_out) ↔ Liquid Reactor G1 (process_in) |
| Thermoset Plastics G1 · Coal-tar phenolics | Process Column G1–G3 | Process Column G1–G3 (fraction_out) ↔ Mixer G2–G3 (feed_in)<br>Mixer G2–G3 (mix_out) ↔ Liquid Reactor G1 (process_in) |
| Thermoset Plastics G1 · Sort and reclaim · 50 / 50 | Waste Treatment Plant G1–G2 | Waste Treatment Plant G1–G2 (filler_out) ↔ Granulator G1–G2 (slurry_in)<br>Waste Treatment Plant G1–G2 (stock_out) ↔ Drawing & Extrusion G1–G3 (stock_in) |
| Thermoset Plastics G2 · Polymer plant | Mixer G2–G3 | Mixer G2–G3 (mix_out) ↔ Liquid Reactor G1 (process_in)<br>Liquid Reactor G1 (liquor_out) ↔ Granulator G1–G2 (slurry_in) |
| Thermoset Plastics G3 · Polymer plant | Mixer G2–G3 | Mixer G2–G3 (mix_out) ↔ Liquid Reactor G1 (process_in)<br>Liquid Reactor G1 (vapour_out) ↔ Condenser G2 / Condenser G3 (gas_in) |
| Thermoset Plastics G4 · Polymer plant | Mixer G2–G3 | Mixer G2–G3 (mix_out) ↔ Liquid Reactor G1 (process_in)<br>Liquid Reactor G1 (liquor_out) ↔ Settling Tank G1–G2 (feed_in) |
| Thermoplastics G1 · Polymer plant | Liquid Reactor G1 | Liquid Reactor G1 (liquor_out) ↔ Granulator G1–G2 (slurry_in) |
| Thermoplastics G2 · Polyolefin line | Gas Reactor G2 | Gas Reactor G2 (product_out) ↔ Drawing & Extrusion G1–G3 (process_in)<br>Drawing & Extrusion G1–G3 (melt_out) ↔ Granulator G1–G2 (slurry_in) |
| Thermoplastics G3 · Polymer plant | Liquid Reactor G1 | Liquid Reactor G1 (vapour_out) ↔ Condenser G2 / Condenser G3 (gas_in)<br>Condenser G2 / Condenser G3 (liquor_out) ↔ Granulator G1–G2 (slurry_in) |
| Thermoplastics G3 · Polycarbonate line | Liquid Reactor G1 | Liquid Reactor G1 (vapour_out) ↔ Contactor G1–G4 (gas_in)<br>Contactor G1–G4 (liquor_out) ↔ Settling Tank G1–G2 (feed_in) |
| Thermoplastics G4 · Specialist polymer line | Liquid Reactor G1 | Liquid Reactor G1 (vapour_out) ↔ Contactor G1–G4 (gas_in) |
| Amine · Chemical plant | Liquid Reactor G1 | Liquid Reactor G1 (liquor_out) ↔ Process Column G1–G3 (process_in) |
