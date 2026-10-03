extends SceneTree
## The sky's shading of the ground: the canopy map (tree crowns hide part of the sky over
## the ground under them, canopy_map.gd), the cloud layer (its share of cover, the weather's
## four-day cycle, and its shadows by day only, lighting_controller.gd) and the pass that
## takes those shadows to standard materials (cloud_shade.gd).
const CanopyMap=preload("res://scripts/canopy_map.gd")
const Trees=preload("res://scripts/tree_library.gd")
const TreeFactory=preload("res://scripts/tree_factory.gd")
const Lighting=preload("res://scripts/lighting_controller.gd")
const CloudShade=preload("res://scripts/cloud_shade.gd")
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
	print("SKY_SHADING_TEST: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)

func canopy_checks() -> void:
	var map:=CanopyMap.new()
	check(is_equal_approx(map.open_at(50.5,40.5),1.0) and is_equal_approx(map.image.get_pixel(150,90).r,1.0),"A map without crowns leaves the sky open")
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
	check(area.has_area() and area.has_point(Vector2i(150,90)),"Adding a crown reports the texels it touched")
	check(not map.set_crown("oak",a,true).has_area(),"Adding a crown twice changes nothing")
	var centre:=map.open_at(50.5,40.5)
	check(absf(centre-open_under(a))<1e-4,"Under an oak the open sky is the view factor's (%.3f, expected %.3f)"%[centre,open_under(a)])
	check(centre>0.3 and centre<0.75,"An oak hides a third to two thirds of the sky over its trunk (%.2f open)"%centre)
	var one_out:=map.open_at(50.5+a[1],40.5)
	check(one_out>centre and one_out<1.0,"A radius out, the crown hides less (%.2f)"%one_out)
	check(is_equal_approx(map.open_at(50.5+a[1]*(CanopyMap.REACH+1.0),40.5),1.0),"Past the crown's reach the sky is open")
	map.refresh(area)
	check(absf(map.image.get_pixel(150,90).r-centre)<=1.0/255.0+1e-4,"Refreshing writes the open sky into the texture")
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
	# The weather: two sunny days, a day of scattered cloud, a cloudy day, again and again.
	var noon:=[]
	for day in range(9): noon.append(lighting.weather_cover(day*24.0+12.0))
	check(noon[0]==0.0 and noon[1]==0.0 and noon[4]==0.0 and noon[5]==0.0 and noon[8]==0.0,"Days 1, 2, 5, 6 and 9 are sunny")
	check(noon[2]>0.2 and noon[2]<0.4 and noon[6]==noon[2],"Days 3 and 7 have scattered cloud (%.2f)"%noon[2])
	check(noon[3]>0.6 and noon[3]<0.8 and noon[7]==noon[3],"Days 4 and 8 are cloudy (%.2f)"%noon[3])
	check(lighting.weather_cover(2*24.0+21.9)==noon[2] and lighting.weather_cover(3*24.0+2.0)==noon[3],"Each day keeps its weather from 02:00 to 22:00")
	check(is_equal_approx(lighting.weather_cover(3*24.0),(noon[2]+noon[3])*0.5),"At midnight the weather is halfway to the next day's")
	var jump:=0.0
	var last:=lighting.weather_cover(40.0)
	for step in range(1,129):
		var cover:=lighting.weather_cover(40.0+step*0.25)
		jump=maxf(jump,absf(cover-last))
		last=cover
	check(jump<0.05,"The weather turns gradually over the night (largest step %.3f in a quarter hour)"%jump)
	lighting.set_look("pristine")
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
	check(lighting.weather_cover(12.0)==0.5 and lighting.weather_cover(99.0)==0.5,"One value gives every day the same weather")
	lighting.set_look("overgrown")
	lighting.game_hours=2*24.0+13.0
	lighting.last_hour=-1.0
	lighting.update(13.0,1)
	check(is_zero_approx(lighting.cloud_layer.w),"Looks without a cloudy sky cast no cloud shadows")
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
