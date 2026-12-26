extends RefCounted
## Every meadow tuft on the map. Tufts stand on a third-of-a-metre grid of spots; each is
## found by rule from its spot, so it has a stable id there, and any 6 m cell can be
## built on its own and in any order (a larger map can build cells as the camera nears
## them). Built cells are cached as ready-to-draw buffers.
##
## Each tuft carries its variant (grass_library.gd), yaw, width, height, a tint and a
## rank. The variant comes from patchy fields (dry ground, flower patches, grazed turf)
## and from the water: rush and tussocks crowd the wet margins and the backswamp. Height
## varies tuft by tuft and by lush and lean patches. The rank orders a cell's tufts so
## drawing its first n thins it evenly with distance.
const GroundCover=preload("res://scripts/ground_cover.gd")
const NorthSwamp=preload("res://scripts/north_swamp.gd")
const Library=preload("res://scripts/grass_library.gd")
const CELL:=6.0
## Spots per metre each way: nine tufts per square metre before bare ground thins them.
const SPOTS:=3
## Floats per tuft in a cell buffer: a 3x4 world transform (rows), then the custom data
## (tint, brightness, rank, variant), as a MultiMesh with custom data stores them.
const STRIDE:=16
## Metre squares that carry grass: the main map, the northern and eastern strips and the
## western annex's southern half.
const REGIONS:=[Rect2i(-260,100,260,420),Rect2i(0,-150,250,350),Rect2i(130,200,120,120)]
## The tufts carry on this far past the map's edge (metres), up the hills, thinning out
## one by one over the last APRON_FADE (the share kept falls cubically, highest ranks
## first), so neither a camera at the edge nor one looking out sees the grass end.
const APRON:=90.0
const APRON_FADE:=35.0

## Past the turf's reach, banks carry this share of tufts at most (thinning to none at
## wetness BANK_REACH), of these variants (grass_library.gd ids): rush, tussock, dry straw
## and fine grass.
const BANK_SHARE:=0.18
const BANK_REACH:=0.5
static var BANK_WEIGHTS:=PackedFloat32Array([1.0,0.0,3.0,1.5,0.0,0.0,0.0,0.0,0.0,3.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0])

## The share of tufts kept at a point of a thinning band (0 at its start, 1 at its end),
## and whether a tuft of a rank is among them (meadow.gdshader draws the same). The share
## falls as (1 - u) to a power: cubic, unless the band thins more gently (up the hills).
static func kept_share(u:float,power:=3.0) -> float:
	return pow(1.0-clampf(u,0.0,1.0),power)

static func keeps(rank:float,u:float) -> bool:
	return rank<kept_share(u)
## Where the settlers start: turf is grazed and trodden short around it.
const CAMP:=Vector2(100.0,100.0)

var terrain
## Vector2i cell -> {"buffer":PackedFloat32Array, "ids":PackedInt64Array, "count":int,
## "low":Vector3, "high":Vector3 (tuft origins' bounds)}, tufts in rank order.
var cells:Dictionary={}
var instance_count:=0
var variant_counts:=PackedInt32Array()

static var _fields:Array[FastNoiseLite]=[]

func _init(owner_terrain) -> void:
	terrain=owner_terrain
	variant_counts.resize(Library.VARIANTS.size())

static func _field(seed_value:int,frequency:float) -> FastNoiseLite:
	var n:=FastNoiseLite.new()
	n.seed=seed_value
	n.frequency=frequency
	return n

## Fertility (the old meadow field), seed patches, flower patches, dry ground, grazing,
## rush patches, lush and lean patches (height).
static func fields() -> Array[FastNoiseLite]:
	if _fields.is_empty():
		_fields=[_field(901,0.055),_field(4417,0.08),_field(7730,0.12),_field(2209,0.03),_field(6151,0.045),_field(3371,0.09),_field(5813,0.16)]
		# Where each wild flower gathers in drifts (grass_library.gd variants 10-15):
		# warped fractal noise, so drifts come in many sizes and ragged shapes rather
		# than even dots; and one broad field that leaves some stretches without drifts.
		for k in range(6):
			var drift:=_field(8111+k*977,0.07)
			drift.fractal_type=FastNoiseLite.FRACTAL_FBM
			drift.fractal_octaves=3
			drift.domain_warp_enabled=true
			drift.domain_warp_amplitude=18.0
			drift.domain_warp_frequency=0.02
			_fields.append(drift)
		_fields.append(_field(3917,0.012))
		# Drifts of the tall and yellow flowers (variants 16-19), made the same way.
		for k in range(4):
			var drift:=_field(12203+k*761,0.06)
			drift.fractal_type=FastNoiseLite.FRACTAL_FBM
			drift.fractal_octaves=3
			drift.domain_warp_enabled=true
			drift.domain_warp_amplitude=18.0
			drift.domain_warp_frequency=0.02
			_fields.append(drift)
	return _fields

## A stable id for the spot (sx, sz) on the third-metre grid.
static func spot_id(sx:int,sz:int) -> int:
	return ((sx+(1<<20))<<21)|(sz+(1<<20))

static func spot_of(id:int) -> Vector2i:
	return Vector2i((id>>21)-(1<<20),(id&((1<<21)-1))-(1<<20))

## A uniform value in [0, 1) for a spot and a purpose (salt), the same on every build.
static func spot_hash(sx:int,sz:int,salt:int) -> float:
	var h:int=sx*374761393+sz*668265263+salt*1442695041
	h=(h^(h>>13))*1274126177
	h^=h>>16
	return float(h&0xFFFFFF)/16777216.0

static func in_grass(x:int,z:int) -> bool:
	return outside_map(x+0.5,z+0.5)<APRON

## How far a point lies outside the map (metres; negative inside): the main square and
## the western annex and southeast meadow (REGIONS). meadow.gdshader draws the same shape.
static func outside_map(x:float,z:float) -> float:
	var p:=Vector2(x,z)
	var main:=_box_distance(p,Vector2(125.0,25.0),Vector2(125.0,175.0))
	var annex:=_box_distance(p,Vector2(-130.0,310.0),Vector2(130.0,210.0))
	return minf(minf(main,annex),_box_distance(p,Vector2(190.0,260.0),Vector2(60.0,60.0)))

static func _box_distance(p:Vector2,centre:Vector2,half:Vector2) -> float:
	var d:=(p-centre).abs()-half
	return Vector2(maxf(d.x,0.0),maxf(d.y,0.0)).length()+minf(maxf(d.x,d.y),0.0)

## Relative weights of the variants around a point; see grass_library.gd for the variants.
static func variant_weights(x:float,z:float,wet:float,marsh:float,fertility:float) -> PackedFloat32Array:
	var f:=fields()
	var seeding:=f[1].get_noise_2d(x,z)*0.5+0.5
	var flowers:=f[2].get_noise_2d(x,z)*0.5+0.5
	var dry:=f[3].get_noise_2d(x,z)*0.5+0.5
	var grazed:=f[4].get_noise_2d(x,z)*0.5+0.5
	grazed=maxf(grazed,1.0-smoothstep(10.0,28.0,Vector2(x,z).distance_to(CAMP)))
	var wet_edge:=smoothstep(0.07,0.2,wet)
	var rushes:=smoothstep(0.35,0.7,f[5].get_noise_2d(x,z)*0.5+0.5)
	var w:=PackedFloat32Array()
	w.resize(20)
	w[0]=1.0
	w[1]=0.6+0.8*dry
	w[2]=0.12+1.1*smoothstep(0.6,0.9,fertility)+1.6*wet_edge+2.0*marsh
	w[3]=1.8*smoothstep(0.55,0.85,dry)*(1.0-wet_edge)
	w[4]=1.4*smoothstep(0.58,0.85,seeding)
	w[5]=2.6*smoothstep(0.6,0.82,flowers)*(1.0-0.6*dry)
	w[6]=2.2*smoothstep(0.6,0.82,1.0-flowers)*smoothstep(0.3,0.65,dry)
	w[7]=1.6*smoothstep(0.55,0.8,grazed)
	w[8]=0.08+2.0*smoothstep(0.62,0.88,grazed)
	w[9]=(5.0*wet_edge+4.0*marsh)*rushes
	# Grazed turf and wet margins crowd out the tall meadow.
	var open:=(1.0-smoothstep(0.55,0.85,grazed))
	for v in [0,1,2,3,4,5,6]: w[v]*=lerpf(0.15,1.0,open)
	# Wild flowers: single sprigs wherever they suit, and drifts where their own field
	# peaks, each in its habitat. Grass stays the rest.
	var dry_ground:=smoothstep(0.4,0.75,dry)
	var suits:=[
		(1.0-wet_edge)*lerpf(0.15,1.0,open),                                  # oxeye daisy
		smoothstep(0.45,0.8,fertility)*(1.0-0.5*wet_edge)*lerpf(0.15,1.0,open), # red campion
		dry_ground*(1.0-0.5*fertility)*(1.0-wet_edge),                        # harebell
		maxf(dry_ground,smoothstep(0.5,0.8,grazed))*(1.0-wet_edge),            # yarrow
		lerpf(0.3,1.5,smoothstep(0.4,0.8,grazed))*(1.0-wet_edge),              # bird's-foot trefoil
		smoothstep(0.3,0.7,dry)*(1.0-wet_edge)*lerpf(0.15,1.0,open),           # poppy
	]
	# Drift peaks per flower, and how strongly each fills its drift (the smaller or paler
	# flowers need denser drifts to read).
	var drift_peaks:=[0.68,0.63,0.63,0.65,0.66,0.65]
	var drift_fill:=[20.0,30.0,30.0,20.0,28.0,20.0]
	var country:=smoothstep(0.45,0.68,f[13].get_noise_2d(x,z)*0.5+0.5)
	for k in range(6):
		var drift:=smoothstep(float(drift_peaks[k]),float(drift_peaks[k])+0.1,f[7+k].get_noise_2d(x,z)*0.5+0.5)*country
		w[10+k]=(0.012+drift*float(drift_fill[k]))*float(suits[k])*(1.0-marsh)
	# Tall flowers in drifts: willowherb on drier margins, wild carrot on fertile open
	# meadow. Yellow ones scattered: ragwort on dry or grazed ground, the odd drift of it;
	# hawkbit singly almost anywhere in the open.
	var tall_suits:=[
		lerpf(0.4,1.0,dry_ground)*(1.0-wet_edge)*lerpf(0.15,1.0,open),                        # willowherb
		lerpf(0.3,1.0,smoothstep(0.35,0.75,fertility))*(1.0-wet_edge)*lerpf(0.15,1.0,open),   # wild carrot
		maxf(dry_ground,smoothstep(0.5,0.8,grazed))*(1.0-wet_edge),                            # ragwort
		(1.0-0.7*wet_edge),                                                                    # hawkbit
	]
	var tall_peaks:=[0.7,0.68,0.7,0.76]
	var tall_fill:=[14.0,16.0,14.0,4.0]
	var tall_sprig:=[0.004,0.006,0.035,0.09]
	for k in range(4):
		var drift:=smoothstep(float(tall_peaks[k]),float(tall_peaks[k])+0.1,f[14+k].get_noise_2d(x,z)*0.5+0.5)*country
		w[16+k]=(float(tall_sprig[k])+drift*float(tall_fill[k]))*float(tall_suits[k])*(1.0-marsh)
	return w

## Flowering variants and the colour their flowers give a stretch of meadow seen from afar.
const BLOOMS:={5:Library.C_BUTTERCUP,6:Library.C_KNAPWEED,10:Library.C_DAISY,11:Library.C_CAMPION,12:Library.C_HAREBELL,13:Library.C_YARROW,14:Library.C_TREFOIL,15:Library.C_POPPY,16:Library.C_WILLOWHERB,17:Library.C_UMBEL,18:Library.C_RAGWORT,19:Library.C_HAWKBIT}

## The ground's meadow families over rect (ground.gdshader, tools/bake_meadow_ground.gd): R dry,
## G sward, B flowers, A rank, and meadow is the rest. One texel per step metres, from
## the same weights that choose tuft variants, so the baked ground and the tufts agree.
## A bloom image, if given, gets the flowers' mean colour (linear) and, in alpha, the share
## of tufts in flower: the ground draws them as flecks where the tufts end.
static func family_image(terrain,rect:Rect2,step:float,bloom:Image=null) -> Image:
	var f:=fields()
	var nx:=int(rect.size.x/step)
	var nz:=int(rect.size.y/step)
	var image:=Image.create(nx,nz,false,Image.FORMAT_RGBA8)
	if bloom!=null: bloom.copy_from(Image.create(nx,nz,false,Image.FORMAT_RGBA8))
	for iz in range(nz):
		for ix in range(nx):
			var x:=rect.position.x+(ix+0.5)*step
			var z:=rect.position.y+(iz+0.5)*step
			var wet:float=terrain.wetness(x,z)
			var marsh:=NorthSwamp.marsh(x,z) if (z<-10.0 and x>=90.0 and x<150.0) else 0.0
			var w:=variant_weights(x,z,wet,marsh,clampf(f[0].get_noise_2d(x,z)*0.5+0.5,0.0,1.0))
			var total:=0.0
			for v in w: total+=v
			var flowering:=0.0
			var hue:=Color(0,0,0,0)
			for v in BLOOMS:
				flowering+=w[v]
				hue+=BLOOMS[v]*w[v]
			image.set_pixel(ix,iz,Color(w[3]/total,(w[7]+w[8])/total,flowering/total,(w[2]+w[9])/total))
			# Far flowers only show on the map's meadow, not on the hills beyond (whose
			# apron has tufts, and flowers among them, only near the camera).
			if bloom!=null and flowering>0.0 and outside_map(x,z)<0.0: bloom.set_pixel(ix,iz,Color(hue.r/flowering,hue.g/flowering,hue.b/flowering,flowering/total))
	return image

static func pick(weights:PackedFloat32Array,roll:float) -> int:
	var total:=0.0
	for w in weights: total+=w
	var target:=roll*total
	for v in range(weights.size()):
		target-=weights[v]
		if target<0.0: return v
	return 0

## Every cell that holds grass, built now.
func build() -> void:
	for key in cell_keys(): cell(key)

## Lowest and highest ground over a cell not yet built (for culling bounds), from a few
## samples, a little generous.
func cell_extent(key:Vector2i) -> Array[Vector3]:
	var low:=Vector3(key.x*CELL,INF,key.y*CELL)
	var high:=Vector3((key.x+1)*CELL,-INF,(key.y+1)*CELL)
	for j in range(4):
		for i in range(4):
			var h:float=terrain.surface_height((key.x+i/3.0)*CELL,(key.y+j/3.0)*CELL)
			low.y=minf(low.y,h-0.5)
			high.y=maxf(high.y,h+0.5)
	return [low,high]

## The cells of the map itself (and those straddling its edge), built with the terrain.
func cell_keys() -> Array[Vector2i]:
	return _keys(false)

## The apron's cells beyond the map's edge, built only when the camera comes near
## (grass_batch.gd): about as much ground again as the map, rarely seen.
func apron_keys() -> Array[Vector2i]:
	return _keys(true)

## Set by tests that never look at the grass (tests/ready_town.gd): the meadow then holds no tufts.
static var bare:=false

func _keys(apron:bool) -> Array[Vector2i]:
	var keys:Array[Vector2i]=[]
	if bare: return keys
	var lo:=Vector2i(REGIONS[0].position)
	var hi:=Vector2i(REGIONS[0].end)
	for region in REGIONS:
		lo=Vector2i(mini(lo.x,region.position.x),mini(lo.y,region.position.y))
		hi=Vector2i(maxi(hi.x,region.end.x),maxi(hi.y,region.end.y))
	lo-=Vector2i(int(APRON),int(APRON))
	hi+=Vector2i(int(APRON),int(APRON))
	for cz in range(floori(lo.y/CELL),ceili(hi.y/CELL)):
		for cx in range(floori(lo.x/CELL),ceili(hi.x/CELL)):
			var outside:=outside_map((cx+0.5)*CELL,(cz+0.5)*CELL)
			# Cells wholly beyond the apron hold nothing.
			if outside>APRON+CELL: continue
			if (outside>CELL*0.75)==apron: keys.append(Vector2i(cx,cz))
	return keys

## The tufts of one cell, built on first use.
func cell(key:Vector2i) -> Dictionary:
	if cells.has(key): return cells[key]
	var record:=_generate(key,true)
	cells[key]=record
	instance_count+=record.count
	for i in range(record.count): variant_counts[int(record.buffer[i*STRIDE+15])]+=1
	return record

## Builds a cell: tufts in rank order. thin=false keeps tufts bare ground would remove.
func _generate(key:Vector2i,thin:bool) -> Dictionary:
	var f:=fields()
	var x0:=floori(key.x*CELL)
	var z0:=floori(key.y*CELL)
	var rows:=PackedFloat32Array()
	var ids:=PackedInt64Array()
	var ranks:=PackedFloat32Array()
	var low:=Vector3(INF,INF,INF)
	var high:=-low
	for z in range(z0,z0+int(CELL)):
		for x in range(x0,x0+int(CELL)):
			if not in_grass(x,z): continue
			# Per square metre: the patchy fields that choose variants and heights.
			var cx:=x+0.5
			var cz:=z+0.5
			var fertility:=clampf(f[0].get_noise_2d(cx,cz)*0.5+0.5,0.0,1.0)
			var metre_wet:float=terrain.wetness(cx,cz)
			var swamp:=z<-10 and x>=90 and x<150
			var metre_marsh:=NorthSwamp.marsh(cx,cz) if swamp else 0.0
			var weights:=variant_weights(cx,cz,metre_wet,metre_marsh,fertility)
			var dry:=f[3].get_noise_2d(cx,cz)*0.5+0.5
			var lush:=lerpf(0.86,1.16,clampf(f[6].get_noise_2d(cx,cz)*0.5+0.5,0.0,1.0))*lerpf(0.94,1.05,fertility)
			# Steep ground is rock (ground.gdshader shows rock on the hills from about 37
			# degrees, bare by 57): the meadow thins out on it from 37 degrees, gone by 52.
			# Only the hills beyond the map are steep enough to matter (the map's own slopes
			# are gentle, its gorge walls wet).
			# The metre's slope (rise per metre, x and z) also shears each tuft's base onto the
			# ground below. Only outside the map: inside it the ground is near flat and the
			# tufts stand level.
			var bare_slope:=0.0
			var gx:=0.0
			var gz:=0.0
			var metre_out:=outside_map(cx,cz)
			if metre_out>0.0:
				gx=float(terrain.surface_height(cx+0.5,cz))-float(terrain.surface_height(cx-0.5,cz))
				gz=float(terrain.surface_height(cx,cz+0.5))-float(terrain.surface_height(cx,cz-0.5))
				bare_slope=smoothstep(0.75,1.3,Vector2(gx,gz).length())
			for spot in range(SPOTS*SPOTS):
				var sx:=x*SPOTS+spot%SPOTS
				var sz:=z*SPOTS+spot/SPOTS
				var px:=(sx+lerpf(0.1,0.9,spot_hash(sx,sz,1)))/SPOTS
				var pz:=(sz+lerpf(0.1,0.9,spot_hash(sx,sz,2)))/SPOTS
				# Turf approaches the river's soil lip; the pond keeps its wider shore. Past the
				# turf's reach the bank carries the odd tuft (rush, tussock, straw), fewer down
				# toward the water (none past wetness 0.5, well above it) and none on steep faces.
				var wet:float=terrain.wetness(px,pz)
				var bank:=false
				if wet>0.13:
					var reach:=maxf(float(terrain.grass_reach(px,pz)),0.13)
					if wet>reach:
						if wet>=BANK_REACH: continue
						var down:=(wet-reach)/(BANK_REACH-reach)
						if spot_hash(sx,sz,13)>=BANK_SHARE*pow(1.0-down,1.5): continue
						var across:=Vector2(terrain.surface_height(px+0.4,pz)-terrain.surface_height(px-0.4,pz),terrain.surface_height(px,pz+0.4)-terrain.surface_height(px,pz-0.4)).length()/0.8
						if across>0.75: continue
						bank=true
				# Open peat in the backswamp: sedge and rush in tussocks, not a lawn.
				if swamp:
					var bog:=NorthSwamp.marsh(px,pz)
					if bog>0.3 and f[0].get_noise_2d(px*2.0,pz*2.0)<bog*0.7-0.25: continue
				# Bare material patches thin the meadow exactly as the ground mosaic shows them.
				if thin and GroundCover.rank(sx,sz,11)>=GroundCover.retention(GroundCover.coverage(px,pz),wet,px): continue
				if bare_slope>0.0 and spot_hash(sx,sz,12)<bare_slope: continue
				# Far out on the apron only the tufts the shader still draws are made (judged from
				# the metre's distance less half its diagonal, so none it draws is left out).
				var out:=metre_out-0.75
				if out>APRON-APRON_FADE and not keeps(spot_hash(sx,sz,8),(out-(APRON-APRON_FADE))/APRON_FADE): continue
				var variant:=pick(BANK_WEIGHTS if bank else weights,spot_hash(sx,sz,3))
				var width:=lerpf(0.83,1.10,spot_hash(sx,sz,4))*lerpf(0.87,1.03,fertility)
				var height:=width*lerpf(0.78,1.28,spot_hash(sx,sz,9))*lush
				var yaw:=spot_hash(sx,sz,5)*TAU
				var tint:=clampf((spot_hash(sx,sz,6)-0.5)*1.1+(dry-0.5)*0.9,-1.0,1.0)
				var ground:float=terrain.surface_height(px,pz)
				var c:=cos(yaw)
				var s:=sin(yaw)
				var rank:=spot_hash(sx,sz,8)
				# Basis(UP, yaw) scaled (width, height, width), its base sheared onto the slope
				# (the x and z axes rise with the ground), as rows, then the custom data.
				rows.append_array([c*width,0.0,s*width,px,width*(gx*c-gz*s),height,width*(gx*s+gz*c),ground,-s*width,0.0,c*width,pz,tint,lerpf(0.88,1.12,spot_hash(sx,sz,7)),rank,variant])
				ids.append(spot_id(sx,sz))
				ranks.append(rank)
				var at:=Vector3(px,ground,pz)
				low=low.min(at)
				high=high.max(at)
	var count:=ids.size()
	# Rank order, so drawing a cell's first n tufts thins it evenly.
	var order:=range(count)
	order.sort_custom(func(a,b): return ranks[a]<ranks[b])
	var buffer:=PackedFloat32Array()
	buffer.resize(count*STRIDE)
	var sorted_ids:=PackedInt64Array()
	sorted_ids.resize(count)
	for i in range(count):
		var from:int=order[i]*STRIDE
		for k in range(STRIDE): buffer[i*STRIDE+k]=rows[from+k]
		sorted_ids[i]=ids[order[i]]
	return {"buffer":buffer,"ids":sorted_ids,"count":count,"low":low,"high":high}

## A tuft's transform from a cell buffer.
static func transform_at(buffer:PackedFloat32Array,i:int) -> Transform3D:
	var o:=i*STRIDE
	return Transform3D(Basis(Vector3(buffer[o],buffer[o+4],buffer[o+8]),Vector3(buffer[o+1],buffer[o+5],buffer[o+9]),Vector3(buffer[o+2],buffer[o+6],buffer[o+10])),Vector3(buffer[o+3],buffer[o+7],buffer[o+11]))

## All tuft transforms, thinned by bare ground or not, cell by cell (tests and tools).
func positions(thin:bool) -> Array[Transform3D]:
	var out:Array[Transform3D]=[]
	for key in cell_keys():
		var record:Dictionary=cell(key) if thin else _generate(key,false)
		for i in range(record.count): out.append(transform_at(record.buffer,i))
	return out

## The tuft at a spot id: {cell, index, transform, variant}, or {} if bare ground or
## water left that spot empty.
func find(id:int) -> Dictionary:
	var spot:=spot_of(id)
	var key:=Vector2i(floori(float(spot.x)/SPOTS/CELL),floori(float(spot.y)/SPOTS/CELL))
	var record:=cell(key)
	var index:=Array(record.ids).find(id)
	if index<0: return {}
	return {"cell":key,"index":index,"transform":transform_at(record.buffer,index),"variant":int(record.buffer[index*STRIDE+15])}
