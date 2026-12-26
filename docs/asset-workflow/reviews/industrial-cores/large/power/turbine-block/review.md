# Gas turbine block · 40 × 60 m

[Standalone mockup](shared-exhaust.png) · [Attached mockup](attached-shared-exhaust.png) · [Measured bay guide](bay-guide.png) · [Installed core](../design.md)

Select a completed Gas Power Plant and use the turbine buttons under Power attachments. The first image shows the front-right bay. Its two exposed trains face the same direction as the core's four. The existing plant supplies the fuel stores, control room and switchyard. One additional block raises plant output to 7,500 kW at G1 or 15,000 kW at G2.

The teal casings, louvred intakes and safety rails follow the installed plant. The project's TL3–4 generators and turbines informed the casing and bearing details. The [Siemens Energy SGT-400](https://assets.siemens-energy.com/dam/d7e01f44-f091-44f2-bf71-b20b010483e1/GT-Portfolio-Brochure-2024__FINAL_Low_Resolution-pdf_Original%20file.pdf#page=15) provided a real-world reference for the turbine package.

Each block requires two builders and 72 base construction hours. Once completed, it shares the core crew. A block prepays 50 units per hour at G1 or 100 at G2. Pauses preserve the remaining charge. The plant shows total output including its blocks.

[All four bays installed](../../../../../../../art_source/industrial_cores/large/power/turbine-block/expanded.png)

## Blender review

[Attached assembly](../../../../../../../art_source/industrial_cores/large/power/turbine-block/attached.blend) · [Editable block](../../../../../../../art_source/industrial_cores/large/power/turbine-block/gas_turbine_block.blend) · [Measured joints](../../../../../../../art_source/industrial_cores/large/power/turbine-block/checks.json)

![Front-right bay](../../../../../../../art_source/industrial_cores/large/power/turbine-block/attached.png)

![Chimney return above the five utility lines](../../../../../../../art_source/industrial_cores/large/power/turbine-block/connections.png)

[Train detail](../../../../../../../art_source/industrial_cores/large/power/turbine-block/trains.png) · [Standalone render](../../../../../../../art_source/industrial_cores/large/power/turbine-block/standalone.png)

The 40 × 60 m block is 12.539 m tall. Both collectors feed one insulated duct. Its outlet rises to 11.04 m above grade to clear the existing heat recovery bypass. A removable curved section takes up the 4.2 m offset between the centre of the bay and the nearer chimney. The five smaller utility connections sit at 1.52 m, spaced 1.057 m apart.

The assembly links the original power station and a single instance of the new block. Each bay has its own return. The rear routes skirt the water tanks. The two left routes cross above the core turbine ducts. The geometry check reopens both files, compares the vertices and opposing normals of all six flange pairs, tests the return against the host geometry and measures how the saddle meets the chimney shell. The installation script checks 24 flange pairs and rejects unintended contacts among the four returns and the host. The Godot tests cover construction, operation, placement, orientation and saved state.

Run from the project root to rebuild and check.

```sh
blender -b -t 5 --factory-startup --python-exit-code 1 --python tools/blender/industrial_cores/large/turbine_block.py
blender -b -t 5 --factory-startup --python-exit-code 1 --python tools/blender/industrial_cores/large/check_turbine_block.py
```

## Built-in ImageGen prompts

1. [Initial arrangement](study-01.txt) · [Image](study-01.png)
2. [Exhaust collector revision](study-02.txt) · [Image](study-02.png)
3. [Generator shaft revision](standalone.txt) · [Image](standalone.png)
4. [Front-right installation](attached.txt) · [Image](attached.png)
5. [First arrangement with exhaust returned to the core](shared-exhaust.txt) · [Image](shared-exhaust.png)
6. [Connected to the existing chimney](attached-shared-exhaust.txt) · [Image](attached-shared-exhaust.png)
