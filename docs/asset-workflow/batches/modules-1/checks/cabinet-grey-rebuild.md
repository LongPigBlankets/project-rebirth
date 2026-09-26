# Cabinet-grey rebuild sweep

Kit `cabinet_grey` is now `(.15,.16,.16)` and is **baked at export**, so every candidate that uses it
needs a fresh build. The industry paint in `scripts/building_finish.gd` changed separately
(manufacturing `Color(2.00,0.95,0.30)` = orange, power `Color(1.28,0.28,0.22)` = dark red); that is a
runtime tint, so it shows in any new preview.

Which families take the new paint (verified in code):

- `power` factory + `"category": "manufacturing"` -> orange: `rolling_mill_g2/g3`, `drawing_extrusion*`.
- `power` factory + `"category": "power"` -> dark red: `compressor_g1..g4`, `generator_g2..g4`.
- `power` factory + `"category": "metallurgy"` -> unchanged blue-grey: `burner_g1..g4`, both lances.
- `workshop` factory (`machine_works`, `assembly_g1/g2`) -> **no industry paint at all**:
  `scripts/workshop_factory.gd:29` takes `_paint_industry` and ignores it, and `paint_accent()` only
  touches materials whose name contains "Blue" (`Workshop_Paint` does not).

Rows are written as each asset finishes.

| asset | build | preview | checks | tri near/med/far | cabinets | paint |
|---|---|---|---|---|---|---|
| `burner_g1` | `burner_g1-v8` | `burner_g1/preview-v8` | 87 checks, 0 failures | 5276/2572/1600 | none (TL2 brick rung uses no cabinet grey) | _pending read_ |
| `burner_g2` | `burner_g2-v10` | `burner_g2/preview-v10` | 269 checks, 0 failures | 5756/3244/1976 | CabinetGrey .15/.16/.16 | _pending read_ |
| `burner_g3` | `burner_g3-v10` | `burner_g3/preview-v10` | 276 checks, 0 failures | 9018/5116/2688 | none (grade uses stainless + accents) | _pending read_ |
| `burner_g4` | `burner_g4-v12` | `burner_g4/preview-v12` | 288 checks, 0 failures | 7980/4744/2880 | CabinetGrey .15/.16/.16 | _pending read_ |
| `compressor_g1` | `compressor_g1-v17` | `compressor_g1/preview-v17` | 70 checks, 0 failures | 9676/5604/1728 | none (TL2 rung) | _pending read_ |
| `compressor_g2` | `compressor_g2-v16` | `compressor_g2/preview-v16` | 92 checks, 0 failures | 12760/6528/3152 | CabinetGrey .15/.16/.16 | _pending read_ |
| `compressor_g3` | `compressor_g3-v15` | `compressor_g3/preview-v15` | 94 checks, 0 failures | 12492/6336/2920 | none (stainless instead) | _pending read_ |
| `compressor_g4` | `compressor_g4-v13` | `compressor_g4/preview-v13` | 92 checks, 0 failures | 15936/6976/3040 | CabinetGrey .15/.16/.16 | _pending read_ |
| `rolling_mill_g2` | `rolling_mill_g2-v17` | `rolling_mill_g2/preview-v17` | 152 checks, 0 failures | 13452/7304/4152 | none (repaint sends non-accent shells to iron) | _pending read_ |
| `rolling_mill_g3` | `rolling_mill_g3-v16` | `rolling_mill_g3/preview-v16` | 129 checks, 0 failures | 15368/7420/4688 | CabinetGrey .15/.16/.16 | _pending read_ |
| `drawing_extrusion` | `drawing_extrusion-v11` | `drawing_extrusion/preview-v11` | 124 checks, 0 failures | 12808/6624/4064 | none (repaint -> iron) | _pending read_ |
| `drawing_extrusion_g2` | `drawing_extrusion_g2-v15` | `drawing_extrusion_g2/preview-v15` | 106 checks, 0 failures | 13076/6760/4560 | CabinetGrey .15/.16/.16 | _pending read_ |
| `drawing_extrusion_g3` | `drawing_extrusion_g3-v17` | `drawing_extrusion_g3/preview-v17` | 103 checks, 0 failures | 17448/8952/4936 | CabinetGrey .15/.16/.16 | _pending read_ |
| `generator_g2` | `generator_g2-v15` | `generator_g2/preview-v15` | 100 checks, 0 failures | 11248/5700/2948 | none | _pending read_ |
| `generator_g3` | `generator_g3-v15` | `generator_g3/preview-v15` | 93 checks, 0 failures | 8150/5300/3032 | local CubicleGrey .11/.12/.12 (darker than kit) | _pending read_ |
| `generator_g4` | `generator_g4-v20` | `generator_g4/preview-v20` | 215 checks, 0 failures | 14880/7420/3864 | CabinetGrey .15/.16/.16 + local CasingGrey .26/.28/.29 | _pending read_ |
| `injection_lance` | `injection_lance-v17` | `injection_lance/preview-v17` | 248 checks, 0 failures | 8700/5062/2512 | none | _pending read_ |
| `electric_injection_lance` | `electric_injection_lance-v19` | `electric_injection_lance/preview-v19` | 273 checks, 0 failures | 11264/6094/3024 | local ControlGrey .20/.215/.21 + Lagging .42/.43/.42 | _pending read_ |
| `machine_works` | `machine_works-v5` | `machine_works/preview-v5` | 45 checks, 0 failures | 11916/6612/2776 | none | _pending read_ |
| `assembly_g1` | `assembly_g1-v5` | `assembly_g1/preview-v5` | 73 checks, 0 failures | 6736/2680/1624 | none | _pending read_ |
| `assembly_g2` | `assembly_g2-v6` | `assembly_g2/preview-v6` | 155 checks, 0 failures | 9984/6080/3548 | CabinetGrey .15/.16/.16 | _pending read_ |
