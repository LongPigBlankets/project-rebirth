extends Node3D
## Spray thrown up by the western river's rapids and the mist drifting off them.
## Presentation only: GPU particles with fixed seeds, lit by the scene, shown with High
## water (water_look.gd). Review captures freeze them (tests/river_look_capture.gd).
const RiverCourse=preload("res://scripts/river_course.gd")

func build() -> void:
	name="RiverSpray"
	var spray:=_material(0.42)
	var mist:=_material(0.07)
	var index:=0
	for rapid in RiverCourse.WEST_RAPIDS:
		# Where each drop lands in the pool below: spray stays low and near the impact.
		var landing:float=rapid.x+rapid.y+0.4
		var half:=RiverCourse.west_half_width(landing)
		var at:=Vector3(RiverCourse.west_centre(landing),RiverCourse.west_level(landing),landing)
		# Droplets flung up where the water breaks, falling back within a second.
		var droplets:=_emitter("Spray%d" % index,at+Vector3(0,0.1,0),Vector3(half*0.75,0.1,1.2),spray,index*2+1)
		droplets.amount=220
		droplets.lifetime=0.85
		var process:ParticleProcessMaterial=droplets.process_material
		process.direction=Vector3(0,1,0.45)
		process.spread=28.0
		process.initial_velocity_min=0.8
		process.initial_velocity_max=2.1
		process.gravity=Vector3(0,-6.5,0)
		process.damping_min=0.4
		process.damping_max=0.9
		process.scale_min=0.05
		process.scale_max=0.17
		add_child(droplets)
		# A low veil of mist that drifts downstream and thins out.
		var veil:=_emitter("Mist%d" % index,at+Vector3(0,0.35,2.0),Vector3(half*0.9,0.25,3.0),mist,index*2+2)
		veil.amount=18
		veil.lifetime=5.5
		var drift:ParticleProcessMaterial=veil.process_material
		drift.direction=Vector3(0,0.35,1)
		drift.spread=20.0
		drift.initial_velocity_min=0.25
		drift.initial_velocity_max=0.6
		drift.gravity=Vector3.ZERO
		drift.scale_min=2.2
		drift.scale_max=4.2
		add_child(veil)
		index+=1

func _emitter(label:String,at:Vector3,extents:Vector3,material:Material,seed_value:int) -> GPUParticles3D:
	var particles:=GPUParticles3D.new()
	particles.name=label
	particles.position=at
	particles.fixed_fps=30
	particles.use_fixed_seed=true
	particles.seed=seed_value
	particles.preprocess=3.0
	particles.visibility_aabb=AABB(-extents-Vector3(1,1,1),extents*2.0+Vector3(2,5,6))
	particles.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var process:=ParticleProcessMaterial.new()
	process.emission_shape=ParticleProcessMaterial.EMISSION_SHAPE_BOX
	process.emission_box_extents=extents
	# Fade in quickly, thin out over the particle's life.
	var ramp:=Gradient.new()
	ramp.set_offset(0,0.0)
	ramp.set_color(0,Color(1,1,1,0))
	ramp.set_offset(1,1.0)
	ramp.set_color(1,Color(1,1,1,0))
	ramp.add_point(0.15,Color(1,1,1,1))
	ramp.add_point(0.6,Color(1,1,1,0.6))
	var fade:=GradientTexture1D.new()
	fade.gradient=ramp
	process.color_ramp=fade
	particles.process_material=process
	var quad:=QuadMesh.new()
	quad.size=Vector2(1,1)
	quad.material=material
	particles.draw_pass_1=quad
	return particles

## A soft, round, lit billboard; `opacity` is its greatest alpha.
func _material(opacity:float) -> StandardMaterial3D:
	var dot:=GradientTexture2D.new()
	dot.fill=GradientTexture2D.FILL_RADIAL
	dot.fill_from=Vector2(0.5,0.5)
	dot.fill_to=Vector2(1.0,0.5)
	var falloff:=Gradient.new()
	falloff.set_color(0,Color(1,1,1,1))
	falloff.set_color(1,Color(1,1,1,0))
	dot.gradient=falloff
	var material:=StandardMaterial3D.new()
	material.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
	material.billboard_mode=BaseMaterial3D.BILLBOARD_PARTICLES
	material.vertex_color_use_as_albedo=true
	material.albedo_color=Color(0.92,0.95,0.95,opacity)
	material.albedo_texture=dot
	material.roughness=1.0
	material.cull_mode=BaseMaterial3D.CULL_DISABLED
	material.proximity_fade_enabled=true
	material.proximity_fade_distance=0.35
	return material
