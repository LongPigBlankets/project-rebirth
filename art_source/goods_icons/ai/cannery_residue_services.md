# Tinned Goods, Red Mud, Maintenance and Compute

One built-in ImageGen concept per item, followed by Blender kit renders and an in-game comparison for owner review. The kit centres each icon at 60 px. All physical props rest on the ground with the vertical axis through the centre. Neither service has freight, a physical footprint or a storage pile.

Create one square WPA-style industrial goods icon mockup, vintage bold screenprint illustration for a strategy game at 60x60 pixels. One single compact subject filling the frame almost edge to edge, no cropping, pure solid warm ivory flat background, no ground or cast shadow. Broad graphic shapes, dark navy contour lines, a few sharp cream edge highlights, bold contrast dark planes, subtle ink grain. Limited harmonious palette. No lettering, border or scenery.

## tinned_goods.png

Tinned Goods. Three short cylindrical sealed food tins stacked in a stable pyramid, two on the bottom, one centred on top. Slightly elevated front view. Ribbed shiny rolled silver rims and a visible silver lid with a pull tab and stamped rings. Each can has a bold label with cream stripes on the edges and one simple cream food silhouette in the middle. Tomato red top can with a cream tomato emblem, teal blue lower left can with a cream fish silhouette, leaf green lower right can with a cream pea pod. No writing or brands.

## red_mud.png

Red Mud, a wet caustic red oxide slurry from bauxite refining. One squat cylindrical steel industrial drum, freshly opened, viewed from above in three quarter orthographic view so we see the entire top. Dark petrol blue steel barrel with two raised silvery blue reinforcing ribs, shiny silver rim. Full to the brim with thick vivid rust red, vermilion and terracotta liquid mud. A broad viscous red drip hangs halfway down the front over the first rib, a smaller shorter drip alongside. Glossy orange swirls on the top surface. No labels, no writing, no lid or other objects.

## maintenance.png

Maintenance service. A thick golden yellow industrial cogwheel with 10 chunky square teeth and a dark central round bore, behind one large shiny silver open-ended combination spanner lying diagonally across it from bottom left ring end to upper right open jaws. Steel blue shadows and light silver highlights. Front facing with slight thickness to the cog, strong legible silhouettes. No other tools, no circle background, no text.

## compute.png

Compute, digital processing as a service. One saturated electric blue cloud silhouette with a cream and pale cyan lightning bolt centred on it, five short straight golden circuit board traces extending down from its flat underside like pins and ending with a round gold contact each. The outer two traces jog diagonally outward, the central one is tallest. Bold thick navy keyline around all edges. Front-facing slight bevel depth like industrial enamel. Make the cloud and lightning bolt large, clear and compact. No chip, no computers, no text, no other elements.

## Integration review

Builder self-review for owner approval. Compared the four references above to Blender renders and the 60 px picker. All edges have 1.52–1.64 px transparent padding. The shared source is tools/goods_icons/goods/last_mile.py. Each matching kit folder contains the Blender scene, metrics and 2048 px and 512 px exports. Game icons are in assets/goods.

- Tinned Goods keeps the three food emblems, pull tabs and rim highlights. The ground stack uses simplified lids. The single-material GLB is 0.245 × 0.123 × 0.218 m with 736 triangles. Use labelled pickup crates and a closed lorry container.
- Red Mud shows slurry in the icon. The closed drum has separate wall sections between hoops to prevent the red band breaking up in pickup views. The single-material GLB is 0.565 × 0.565 × 0.750 m with 402 triangles. Wet residue uses the framed lorry tank with a red shell and a blue frame. The filter press and basin remain design proposals.
- Maintenance uses a silver spanner over a ten-tooth wheel. The gear angle clears the open jaw. Compute uses five contacts and a two-tone lightning bolt. Both are building services with no cargo model.
- Verified ground captures and both vehicles at four fill levels for physical goods. Godot catalogue validation, freight and accounting passed. The two services reject hauling. Both visual reviews were rebuilt. Recipe artwork checked at 1440 and 500 px viewport widths.
