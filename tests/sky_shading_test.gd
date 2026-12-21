extends SceneTree
## The sky's shading of the ground: the canopy map (tree crowns hide part of the sky over
## the ground under them, canopy_map.gd), the weather (weather.gd: the five-day cloud cycle
## and the weekly rain), the cloud layer (its share of cover and its shadows by day only,
## lighting_controller.gd) and the pass that takes those shadows to standard materials
## (cloud_shade.gd).
const CanopyMap=preload("res://scripts/canopy_map.gd")
const Trees=preload("res://scripts/tree_library.gd")
const TreeFactory=preload("res://scripts/tree_factory.gd")
const Lighting=preload("res://scripts/lighting_controller.gd")
const Weather=preload("res://scripts/weather.gd")
const CloudShade=preload("res://scripts/cloud_shade.gd")
const RainView=preload("res://scripts/rain_view.gd")
var checks:=0
var failures:=0
func _init() -> void: run.call_deferred()
func check(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)

## Share of the sky a crown leaves open straight under its centre (a disc of the crown's
## radius at its underside's height: view factor 1 / (1 + (h / r)^2)).
func open_under(crown:Array) -> float:
	var h:float=crown[2]/crown[1]
	return 1.0-float(crown[3])/(1.0+h*h)

func run() -> void:
	canopy_checks()
	cloud_checks()
	overlay_checks()
	await rain_checks()
	print("SKY_SHADING_TEST: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)

func canopy_checks() -> void:
	var map:=CanopyMap.new()
	var texel:=Vector2i(Vector2(50.5,40.5)-CanopyMap.ORIGIN)
	check(is_equal_approx(map.open_at(50.5,40.5),1.0) and is_equal_approx(map.image.get_pixelv(texel).r,1.0),"A map without crowns leaves the sky open")
	# Real crowns from the tree factory: a broadleaf and a conifer.
	var oak:=TreeFactory.create(4,Trees.OAK)
	var fir:=TreeFactory.create(9,Trees.FIR)
	var holder:=Node3D.new()
	root.add_child(holder)
	holder.add_child(oak)
	holder.add_child(fir)
	oak.global_position=Vector3(50.5,0.0,40.5)
	fir.global_position=Vector3(54.5,0.0,40.5)
	var a:=CanopyMap.crown_of(oak)
	var b:=CanopyMap.crown_of(fir)
	check(a.size()==4 and a[0]==Vector2(50.5,40.5),"An oak's crown stands where the oak does")
	check(a[1]>2.0 and a[1]<10.0 and a[2]>1.0 and a[2]<a[1]*2.0,"An oak's crown is a few metres across, its underside above head height (radius %.1f, underside %.1f)"%[a[1],a[2]])
	check(b.size()==4 and b[3]>a[3],"A fir's crown is denser than an oak's")
	var bare:=MeshInstance3D.new()
	check(CanopyMap.crown_of(bare).is_empty(),"A node that is no tree has no crown")
	bare.free()
	var area:=map.set_crown("oak",a,true)
	check(area.has_area() and area.has_point(texel),"Adding a crown reports the texels it touched")
	check(not map.set_crown("oak",a,true).has_area(),"Adding a crown twice changes nothing")
	var centre:=map.open_at(50.5,40.5)
	check(absf(centre-open_under(a))<1e-4,"Under an oak the open sky is the view factor's (%.3f, expected %.3f)"%[centre,open_under(a)])
	check(centre>0.3 and centre<0.75,"An oak hides a third to two thirds of the sky over its trunk (%.2f open)"%centre)
	var one_out:=map.open_at(50.5+a[1],40.5)
	check(one_out>centre and one_out<1.0,"A radius out, the crown hides less (%.2f)"%one_out)
	check(is_equal_approx(map.open_at(50.5+a[1]*(CanopyMap.REACH+1.0),40.5),1.0),"Past the crown's reach the sky is open")
	map.refresh(area)
	check(absf(map.image.get_pixelv(texel).r-centre)<=1.0/255.0+1e-4,"Refreshing writes the open sky into the texture")
	# Overlapping crowns hide the sky independently; either comes away again exactly.
	var alone:=map.open_at(52.5,40.5)
	map.set_crown("fir",b,true)
	var fir_only:=CanopyMap.new()
	fir_only.set_crown("fir",b,true)
	check(absf(map.open_at(52.5,40.5)-alone*fir_only.open_at(52.5,40.5))<1e-4,"Two crowns leave the product of the sky each leaves")
	map.set_crown("oak",a,false)
	check(absf(map.open_at(52.5,40.5)-fir_only.open_at(52.5,40.5))<1e-5,"Felling the oak leaves the fir's shade alone")
	check(not map.set_crown("oak",a,false).has_area(),"Felling a felled tree changes nothing")
	map.set_crown("fir",b,false)
	var cleared:=true
	for i in range(map.log_open.size()): cleared=cleared and absf(map.log_open[i])<1e-5
	check(cleared,"Felling every tree opens the sky again everywhere")
	# However deep the wood, some light bounces down from the crowns.
	for i in range(20): map.set_crown(i,a,true)
	check(is_equal_approx(map.open_at(50.5,40.5),CanopyMap.FLOOR),"Under the deepest wood the floor holds (%.3f)"%map.open_at(50.5,40.5))
	# Crowns at the map's corner are cut to it.
	var corner:=map.set_crown("corner",[Vector2(CanopyMap.ORIGIN.x,CanopyMap.ORIGIN.y),6.0,4.0,0.8],true)
	check(corner.position==Vector2i.ZERO and corner.end.x<30 and corner.end.y<30,"A crown at the map's corner stays inside it")
	map.refresh()
	holder.queue_free()

func cloud_checks() -> void:
	var holder:=Node3D.new()
	root.add_child(holder)
	var sun:=DirectionalLight3D.new()
	holder.add_child(sun)
	var lighting:=Lighting.new()
	lighting.configure(Environment.new(),sun)
	# The threshold gives the share of cloud asked for, over the noise the shaders read.
	var image:=lighting.cloud_noise.get_image()
	image.clear_mipmaps()
	var data:=image.get_data()
	for cover in [0.1,0.3,0.5,0.7]:
		var threshold:=lighting.cloud_threshold(cover)
		var above:=0
		for i in range(0,data.size(),2):
			if float(data[i])/255.0*(0.7+0.6*float(data[i+1])/255.0)>threshold: above+=1
		var share:=float(above)/float(data.size()/2)
		check(absf(share-cover)<0.015,"A cloud cover of %.2f makes %.3f of the sky cloud"%[cover,share])
	check(is_equal_approx(lighting.cloud_threshold(0.0),1.0),"No cover, no cloud")
	# The cloud: two sunny days, scattered cloud, a cloudy day, a day of full cloud, again.
	var noon:=[]
	for day in range(11): noon.append(Weather.cycle_cover(day*24.0+12.0))
	check(noon[0]==0.0 and noon[1]==0.0 and noon[5]==0.0 and noon[6]==0.0 and noon[10]==0.0,"Days 1, 2, 6, 7 and 11 are sunny")
	check(noon[2]>0.2 and noon[2]<0.4 and noon[7]==noon[2],"Days 3 and 8 have scattered cloud (%.2f)"%noon[2])
	check(noon[3]>0.6 and noon[3]<0.8 and noon[8]==noon[3],"Days 4 and 9 are cloudy (%.2f)"%noon[3])
	check(noon[4]==1.0 and noon[9]==1.0,"Days 5 and 10 have full cloud")
	check(Weather.cycle_cover(2*24.0+21.9)==noon[2] and Weather.cycle_cover(3*24.0+2.0)==noon[3],"Each day keeps its cloud from 02:00 to 22:00")
	check(is_equal_approx(Weather.cycle_cover(3*24.0),(noon[2]+noon[3])*0.5),"At midnight the cloud is halfway to the next day's")
	var jump:=0.0
	var last:=Weather.cycle_cover(40.0)
	for step in range(1,385):
		var cover:=Weather.cycle_cover(40.0+step*0.25)
		jump=maxf(jump,absf(cover-last))
		last=cover
	# Even full cloud to clear sky takes the four hours of the night's turn.
	check(jump<0.1,"The cloud turns gradually over the night (largest step %.3f in a quarter hour)"%jump)
	# Rain: one spell a week, its day and hours picked by the game's seed.
	var spells_ok:=true
	var weeks_ok:=true
	var gaps:=[]
	var last_rain:=-1
	for seed in [0,1,7,123456,4000000000]:
		for week in range(30):
			var rainy:=[]
			for day in range(week*7,week*7+7):
				var spell:=Weather.spell(day,seed)
				if spell.y<=0.0: continue
				rainy.append(day)
				spells_ok=spells_ok and spell.x>=7.0 and spell.x<=15.0 and spell.y>=3.0 and spell.y<=7.0 and spell.x+spell.y<=22.0 and spell.z>=0.6 and spell.z<=1.0
			weeks_ok=weeks_ok and rainy.size()==1 and (week>0 or rainy[0]>=2)
			if seed==0 and not rainy.is_empty():
				if last_rain>=0: gaps.append(rainy[0]-last_rain)
				last_rain=rainy[0]
	check(weeks_ok,"Every week has one day of rain, never the first two days")
	check(spells_ok,"Rain falls by day: starting 07:00 to 15:00, three to seven hours, ending by 22:00")
	var mean:=0.0
	for gap in gaps: mean+=float(gap)
	mean/=float(gaps.size())
	check(absf(mean-7.0)<0.5 and gaps.min()<7 and gaps.max()>7,"About every seventh day, at random (gaps %d to %d days, mean %.1f)"%[gaps.min(),gaps.max(),mean])
	var differ:=false
	for week in range(10):
		for day in range(week*7,week*7+7):
			if (Weather.spell(day,1).y>0.0)!=(Weather.spell(day,2).y>0.0): differ=true
	check(differ,"Games with other seeds rain on other days")
	var rain_day:=-1
	for day in range(7):
		if Weather.spell(day,5).y>0.0: rain_day=day
	var spell:=Weather.spell(rain_day,5)
	var begin:=rain_day*24.0+spell.x
	var finish:=begin+spell.y
	check(Weather.rain(begin-0.1,5)==0.0 and Weather.rain(finish+0.1,5)==0.0 and is_equal_approx(Weather.rain((begin+finish)*0.5,5),spell.z),"It rains only over the spell, at the spell's strength")
	check(is_equal_approx(Weather.front((begin+finish)*0.5,5),1.0) and Weather.front(begin-Weather.FRONT_HOURS-0.1,5)==0.0 and Weather.front(finish+Weather.FRONT_HOURS+0.1,5)==0.0,"Cloud covers the sky over the spell, building three hours ahead and clearing three after")
	check(Weather.cover((begin+finish)*0.5,5)==1.0,"While it rains the sky is full of cloud")
	check(Weather.wetness(begin-0.1,5)==0.0 and is_equal_approx(Weather.wetness(begin+Weather.SOAK_HOURS+0.1,5),1.0) and Weather.wetness(finish+Weather.DRY_HOURS+0.1,5)==0.0 and Weather.wetness(finish+Weather.DRY_HOURS*0.5,5)>0.2,"Rain soaks the ground within an hour, and it dries over six")
	var wet_jump:=0.0
	var wet_last:=Weather.wetness(begin-1.0,5)
	for step in range(1,80):
		var wet:=Weather.wetness(begin-1.0+step*0.25,5)
		wet_jump=maxf(wet_jump,absf(wet-wet_last))
		wet_last=wet
	check(wet_jump<0.3,"The ground wets and dries gradually (largest step %.2f in a quarter hour)"%wet_jump)
	lighting.set_look("pristine")
	# The cycle's cloud alone: held dry.
	lighting.rain_override=0.0
	lighting.game_hours=2*24.0+13.0
	lighting.last_hour=-1.0
	lighting.update(13.0,1)
	check(is_equal_approx(lighting.cloud_layer.w,lighting.cloud_shadow) and lighting.cloud_layer.z<1.0,"Clouds cast their shadows by day")
	check(lighting.sky_sheen.y>0.0 and lighting.sky_sheen.y<1.0,"Grass mirrors a share of the sky by day (%.3f of the sun)"%lighting.sky_sheen.y)
	check(lighting.cloud_fill>0.1 and lighting.cloud_fill<0.6,"At midday the sky's fill is a tenth to over half of the sun's light (%.2f)"%lighting.cloud_fill)
	var scattered:=lighting.cloud_layer
	var scattered_fill:=lighting.cloud_fill
	lighting.game_hours=3*24.0+13.0
	lighting.update(13.0,1)
	check(lighting.cloud_layer.z<scattered.z and lighting.cloud_fill>scattered_fill,"A cloudy day has more cloud, and more of the light comes from the sky")
	lighting.game_hours=13.0
	lighting.update(13.0,1)
	check(is_zero_approx(lighting.cloud_layer.w) and is_equal_approx(lighting.cloud_layer.z,1.0),"A sunny day has no clouds or cloud shadows")
	# Fast-forward holds the light at noon, but the weather still changes.
	lighting.game_hours=24.0+12.0
	lighting.update(12.0,5)
	lighting.game_hours=2*24.0+12.0
	lighting.update(12.0,5)
	check(is_equal_approx(lighting.cloud_layer.z,scattered.z),"At 5x the weather still turns (threshold %.2f)"%lighting.cloud_layer.z)
	lighting.game_hours=2*24.0+23.0
	lighting.last_hour=-1.0
	lighting.update(23.0,1)
	check(is_zero_approx(lighting.cloud_layer.w) and lighting.sky_sheen==Vector3.ZERO,"No cloud shadows or sheen by night")
	lighting.weather=[0.5]
	check(Weather.cycle_cover(12.0,lighting.weather)==0.5 and Weather.cycle_cover(99.0,lighting.weather)==0.5,"One value gives every day the same cloud")
	lighting.weather=Weather.CYCLE.duplicate()
	# Captures can force rain, or keep a day dry.
	lighting.rain_override=1.0
	lighting.game_hours=13.0
	lighting.last_hour=-1.0
	lighting.update(13.0,1)
	check(lighting.cloud_cover==1.0 and lighting.rain_amount==1.0 and lighting.wetness==1.0 and lighting.rain_shown()==1.0,"Forced rain brings full cloud and wet ground")
	check(is_equal_approx(lighting.cloud_layer.w,lighting.cloud_shadow_full),"Under full cloud the sun casts almost no shadow")
	lighting.rain_override=0.0
	lighting.game_hours=rain_day*24.0+13.0
	lighting.weather_seed=5
	lighting.update(13.0,1)
	check(lighting.rain_amount==0.0 and lighting.wetness==0.0,"Held dry, a day of rain stays dry")
	lighting.rain_override=-1.0
	lighting.game_hours=(begin+finish)*0.5
	lighting.update(13.0,1)
	check(is_equal_approx(lighting.rain_amount,spell.z) and lighting.cloud_cover==1.0,"Following the weather, the spell rains")
	lighting.weather_seed=0
	lighting.set_look("overgrown")
	lighting.game_hours=2*24.0+13.0
	lighting.last_hour=-1.0
	lighting.update(13.0,1)
	check(is_zero_approx(lighting.cloud_layer.w),"Looks without a cloudy sky cast no cloud shadows")
	lighting.rain_override=1.0
	lighting.update(13.0,1)
	check(lighting.rain_shown()==0.0,"Nor does rain fall in them")
	lighting.rain_override=-1.0
	# The wind carries the clouds with game time, downwind, wrapping round the noise's repeat.
	lighting.game_hours=10.0
	lighting.update(13.0,1)
	var from:=lighting.cloud_offset
	lighting.game_hours=12.0
	lighting.update(13.0,1)
	var moved:=(from-lighting.cloud_offset).posmod(lighting.cloud_scale)
	var expected:=(Lighting.CLOUD_WIND.normalized()*lighting.cloud_drift*2.0).posmod(lighting.cloud_scale)
	check(moved.distance_to(expected)<0.01,"In two game hours the clouds drift %.0f m downwind (%.0f m)"%[expected.length(),moved.length()])
	lighting.game_hours=1e6
	lighting.update(13.0,1)
	check(lighting.cloud_offset.x>=0.0 and lighting.cloud_offset.x<lighting.cloud_scale and lighting.cloud_offset.y>=0.0 and lighting.cloud_offset.y<lighting.cloud_scale,"The clouds' offset stays within one repeat of their noise")
	holder.queue_free()

func overlay_checks() -> void:
	var plain:=StandardMaterial3D.new()
	var unshaded:=StandardMaterial3D.new()
	unshaded.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	var glass:=StandardMaterial3D.new()
	glass.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
	var leaves:=StandardMaterial3D.new()
	leaves.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	var lamp:=StandardMaterial3D.new()
	lamp.emission_enabled=true
	check(CloudShade.takes(plain) and CloudShade.takes(null),"Plain standard materials take cloud shadows from the overlay")
	check(not CloudShade.takes(unshaded) and not CloudShade.takes(glass) and not CloudShade.takes(leaves) and not CloudShade.takes(lamp),"Unlit, see-through, cut-out and glowing materials do not")
	check(not CloudShade.takes(ShaderMaterial.new()),"Shader materials take the clouds in their own light")
	var holder:=Node3D.new()
	root.add_child(holder)
	var meshes:={}
	for pair in [["plain",plain],["unshaded",unshaded],["glass",glass]]:
		var mesh:=MeshInstance3D.new()
		mesh.mesh=BoxMesh.new()
		mesh.material_override=pair[1]
		holder.add_child(mesh)
		meshes[pair[0]]=mesh
	var mixed:=MeshInstance3D.new()
	var two:=ArrayMesh.new()
	for material in [plain,leaves]:
		var box:=BoxMesh.new().get_mesh_arrays()
		two.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,box)
		two.surface_set_material(two.get_surface_count()-1,material)
	mixed.mesh=two
	holder.add_child(mixed)
	var shade_only:=MeshInstance3D.new()
	shade_only.mesh=BoxMesh.new()
	shade_only.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	holder.add_child(shade_only)
	CloudShade.set_enabled(true)
	CloudShade.cover(holder)
	check(meshes.plain.material_overlay==CloudShade.overlay and CloudShade.overlay!=null,"A plain mesh gets the overlay")
	check(meshes.unshaded.material_overlay==null and meshes.glass.material_overlay==null,"Unlit and see-through meshes do not")
	check(mixed.material_overlay==null,"A mesh with a cut-out surface does not (the overlay would darken its holes)")
	check(shade_only.material_overlay==null,"Shadow-only casters do not")
	CloudShade.cover(holder)
	var count:=0
	for ref in CloudShade.covered:
		if ref.get_ref()==meshes.plain: count+=1
	check(count==1,"Covering twice lists a mesh once")
	CloudShade.set_enabled(false)
	check(meshes.plain.material_overlay==null,"With no cloud shadows the overlay comes off")
	CloudShade.set_enabled(true)
	check(meshes.plain.material_overlay==CloudShade.overlay,"And goes back on with them")
	CloudShade.allowed=false
	CloudShade.set_enabled(true)
	check(meshes.plain.material_overlay==null,"Held off, it stays off")
	CloudShade.allowed=true
	CloudShade.set_enabled(true)
	holder.free()
	CloudShade.set_enabled(false)
	CloudShade.set_enabled(true)
	check(CloudShade.covered.is_empty(),"Freed meshes leave the list")

func rain_checks() -> void:
	var camera:=Camera3D.new()
	camera.fov=42.0
	root.add_child(camera)
	camera.make_current()
	camera.global_position=Vector3(100.0,60.0,160.0)
	camera.look_at(Vector3(100.0,0.0,99.0))
	var rain:=RainView.new()
	root.add_child(rain)
	await process_frame
	check(rain.sheets.size()==RainView.DISTANCES.size(),"Rain falls on %d sheets"%rain.sheets.size())
	var shaded:=true
	for sheet in rain.sheets: shaded=shaded and sheet.material_override is ShaderMaterial and (sheet.material_override as ShaderMaterial).shader==RainView.SHADER and sheet.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	check(shaded,"Each sheet draws the rain shader and casts no shadow")
	rain.amount=0.0
	rain._process(0.0)
	check(not rain.visible,"Dry, no sheet is drawn")
	rain.amount=0.7
	rain._process(0.0)
	check(rain.visible,"In rain the sheets are drawn")
	var placed:=true
	var covering:=true
	var forward:=-camera.global_transform.basis.z
	var spread:=2.0*tan(deg_to_rad(camera.fov)*0.5)
	for i in range(rain.sheets.size()):
		var sheet:=rain.sheets[i]
		var distance:float=RainView.DISTANCES[i]
		placed=placed and sheet.global_position.distance_to(camera.global_position+forward*distance)<0.01
		covering=covering and sheet.global_transform.basis.y.length()>=distance*spread and absf(sheet.global_transform.basis.z.normalized().dot(-forward))>0.999
	check(placed,"The sheets hang in front of the camera, nearest first")
	check(covering,"Each sheet faces the camera and fills the view at its distance")
	rain.queue_free()
	camera.queue_free()
