# Recovered ore artwork

The Project Rebirth worktree at `tripo-studio-mcp-setup-a9c1ff` contained 20 Blender studies. These sixteen installed icons use its working files, including refinements made after commit `405377a`. The PNGs in `original/` are the original Rebirth renders. The game uses fresh renders with the current Rebirth margins and the original proportions.

| Inventory good | Scene recipe | Variant | Loose freight |
|---|---|---|---|
| Bauxite | ore_cluster.json | bauxite | Broken orange rocks with cream highlights |
| Chromium Ore | ores.json | chromium_ore | Grey stone with sage seams |
| Cobalt Ore | cobalt_ore.json | cobalt_ore | Blue stone with rose seams |
| Copper Ore | ores.json | copper_ore | Red oxide with green seams |
| Gold Ore | pyrite.json | Single design | Interlocked brass-coloured cubes |
| Cassiterite | cassiterite.json | cassiterite | Dark tin-bearing stones and ochre pebbles |
| Galena | ore_crystals.json | galena | Blocky lead-grey crystals with clipped corners |
| Ilmenite | ilmenite.json | ilmenite | Dark tapered fragments with red fractures |
| Lithium Ore | ores.json | lithium_ore | Lilac stone with plum and cream seams |
| Manganese Ore | ores.json | manganese_ore | Grey-brown stone with ochre seams |
| Nickel Ore | nickel_ore.json | Single design | Green shards in rust-red rock |
| Rare Earth Ore | rare_earth_ore.json | Single design | Ridged pale fragments and tarnished dark crystals |
| Silver Ore | ore_crystals.json | silver_ore | Light silver-grey crystals with clipped corners |
| Tantalum Ore | tantalum_ore.json | Single design | Deep blue blades with red streaks in pale rock |
| Tungsten Ore | tungsten_ore.json | Single design | Dark wolframite blades and pale quartz points |
| Zinc Ore | ore_cluster.json | zinc_ore | Blue-grey stones with ochre weathering |

Gold Ore borrows the Pyrite shape as an inventory symbol. The catalogue keeps one Gold Ore ID.

## Rebuild

Run these commands from the repository root. Each command runs Blender in the background and writes an editable scene, preview renders, 512 and 2048 px icons and geometry metrics to a scratch directory.

```sh
python3 tools/goods_icons/mesh_goods/make.py art_source/goods_icons/kit/ores/ore_cluster.json /tmp/rebirth-bauxite --variant bauxite
python3 tools/goods_icons/mesh_goods/make.py art_source/goods_icons/kit/ores/ores.json /tmp/rebirth-chromium --variant chromium_ore
python3 tools/goods_icons/mesh_goods/make.py art_source/goods_icons/kit/ores/cobalt_ore.json /tmp/rebirth-cobalt --variant cobalt_ore
python3 tools/goods_icons/mesh_goods/make.py art_source/goods_icons/kit/ores/ores.json /tmp/rebirth-copper --variant copper_ore
python3 tools/goods_icons/mesh_goods/make.py art_source/goods_icons/kit/ores/pyrite.json /tmp/rebirth-gold
python3 tools/goods_icons/mesh_goods/make.py art_source/goods_icons/kit/ores/cassiterite.json /tmp/rebirth-cassiterite --variant cassiterite
python3 tools/goods_icons/mesh_goods/make.py art_source/goods_icons/kit/ores/ore_crystals.json /tmp/rebirth-galena --variant galena
python3 tools/goods_icons/mesh_goods/make.py art_source/goods_icons/kit/ores/ilmenite.json /tmp/rebirth-ilmenite --variant ilmenite
python3 tools/goods_icons/mesh_goods/make.py art_source/goods_icons/kit/ores/ores.json /tmp/rebirth-lithium_ore --variant lithium_ore
python3 tools/goods_icons/mesh_goods/make.py art_source/goods_icons/kit/ores/ores.json /tmp/rebirth-manganese_ore --variant manganese_ore
python3 tools/goods_icons/mesh_goods/make.py art_source/goods_icons/kit/ores/nickel_ore.json /tmp/rebirth-nickel_ore
python3 tools/goods_icons/mesh_goods/make.py art_source/goods_icons/kit/ores/rare_earth_ore.json /tmp/rebirth-rare_earth_ore
python3 tools/goods_icons/mesh_goods/make.py art_source/goods_icons/kit/ores/ore_crystals.json /tmp/rebirth-silver_ore --variant silver_ore
python3 tools/goods_icons/mesh_goods/make.py art_source/goods_icons/kit/ores/tantalum_ore.json /tmp/rebirth-tantalum_ore
python3 tools/goods_icons/mesh_goods/make.py art_source/goods_icons/kit/ores/tungsten_ore.json /tmp/rebirth-tungsten_ore
python3 tools/goods_icons/mesh_goods/make.py art_source/goods_icons/kit/ores/ore_cluster.json /tmp/rebirth-zinc_ore --variant zinc_ore
```

The 512 px output goes in `assets/goods/<id>.png`. The kit directory at `art_source/goods_icons/kit/<id>/` holds the editable scene, both render sizes and the metrics. The source folder here includes the relief maps and guides for the rock and the four-piece cluster. Nickel, Rare Earth, Tantalum and Tungsten each have a source mesh and a palette map. The Rare Earth scene references the original files named `hafnium_mesh.glb` and `hafnium_planes.png`.

Freight uses the matching `<id>_freight` target in `tools/asset-build`. Each target exports a loose pile and four fill levels each for the pickup bed and lorry hopper. The ore fragments and mineral seams are 3D geometry. They scale independently of the inventory framing.
