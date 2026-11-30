# Initial saved-model review — 2026-11-14

**Revise.** These are diagnostic first-source results, not the final appearance or engineering verdict. The owner is consolidating corrections. All tests reopened the `.blend` independently in background Blender. The original helper was frozen before tests; layouts record the independently chosen human route, including walking around parked gates. No builder edits were made by this reviewer.

| Source | Near checks | Material findings |
|---|---:|---|
| G1 v2 | 450 | Upper west sway brace obstructs middle route; heater service cannot reach existing low terminals from available deck; round/square discharge joint has a0.130m open transition. |
| G2 v1 | 520 | Same middle-route brace obstruction; radiator supply gap22.3mm and pump-to-cooler gap28mm. |
| G3 v1 | 500 | Roof spur side rails fence across the transverse bridge; exchanger support gap255mm, guide/post gaps80mm, saddle/foot gaps5mm; exchanger inlet gap5mm. |
| G4 v2 | 319 | Core-feed gap245mm; vacuum-annulus gap95mm and trap/pump gaps5–10mm; radiator gaps20/28mm, receiver-cooling gaps15mm, actuator-cooling gaps18/67.8mm. |

Detailed measured results are `access-audit-near.json` in each named build directory beneath `.asset-image/heat-batteries-2026-11-14/builds/`. Their source/layout hashes bind those diagnostic runs. Subsequent layout corrections must be rerun against the final source; do not copy the old reports as a final pass.

Both ladder flights and receiving-floor stances passed on the first three grades; G4's single flight also passed. G2 actuator, G3 pump controls, and G4 cover/actuator/cabinet stances passed. These local successes do not excuse the obstructed connections between them.

G1's initial shortest upper route crossed the parked gate; a tested eastward bypass through X0.8 resolves that route without changing hardware. The middle-floor brace remains a hardware obstruction. A failed G3 return-to-tank test was corrected to select the complete casing including its upper painted section, rather than the lower grey mesh alone. G4's original argon-control stance crossed the inlet itself; the revised sideways stance is awaiting the next source run.

Additional source findings were sent as one repair batch: grounding pads under elevated baseplates; G1 blower support; G3 independent ullage lines as promised by the brief; G4 actual shutter blade, connected receiver inlet/outlet manifolds, core feedthrough distinct from vacuum annulus, and a connected coolant-flow indicator instead of an open-ended branch. Actual correction and closure still require saved-mesh evidence.

The G4 north standard port fitting reaches Z−4.005. This is within the existing candidate export edge allowance of0.02m. The audit helper now explicitly reports `PortFitting_*` geometry under that allowance while keeping process hardware within±4m. This changes neither the shared kit nor the export threshold.

Near-grating support uses dense sole-area rays and requires several contacts ahead and behind each foot centre. It does not require every arbitrary corner to hit a bar. All LOD body/head collision tests remain strict; medium/far simplified grating is checked as an assembly, not presented as a physical foot-support simulation. Final all-LOD and visual reviews are pending.
