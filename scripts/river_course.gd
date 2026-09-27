extends RefCounted
## Shapes of the map's rivers, shared by the map generator (gameplay water tiles), the
## terrain (banks and valleys) and the water field (the visual continuation beyond the
## map). Pure functions of tile rows and world positions; no state.

## First (west) water column of the floodplain river on tile row y. Rows beyond the
## map continue the same curves, so the channel runs on into the surrounding hills.
static func main_left(y:int) -> int:
	if y<0: return 23-roundi(sin(float(y)*0.12)*1.5)
	if y>99: return main_left(99)-roundi(sin((y-99.5)*0.12)*1.5)
	return 23+roundi(sin(y*0.075)*5)

## Water columns of the floodplain river on tile row y.
static func main_width(_y:int) -> int:
	return 4

static func main_span(y:int) -> Vector2i:
	return Vector2i(main_left(y),main_left(y)+main_width(y)-1)

## Centre (world x, metres) of the floodplain river at world z, following the same
## curves without the tiles' one-column steps; the hill valleys beyond the map use it.
static func main_centre(z:float) -> float:
	var y:=z*0.5-0.5
	var left:float
	if y<0.0: left=23.0-sin(y*0.12)*1.5
	elif y>99.0: left=main_left(99)-sin((y-99.5)*0.12)*1.5
	else: left=23.0+sin(y*0.075)*5.0
	return left*2.0+main_half_width(z)

## Half the water width (metres) of the floodplain river at world z, without tile steps.
static func main_half_width(_z:float) -> float:
	return 4.0
