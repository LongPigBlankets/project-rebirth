shader_type spatial;
uniform vec3 meadow_tint=vec3(0.43,0.64,0.56);
uniform float look_saturation : hint_range(0.0,1.0) = 1.0;
uniform float ground_detail_amount : hint_range(0.0,1.0) = 1.0;
uniform sampler2D ground_mosaic : filter_linear_mipmap, repeat_disable;
uniform sampler2D dirt_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D dirt_surface : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D grass_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D grass_surface : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D meadow_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D soil_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D soil_surface : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rock_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rock_surface : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D riverbed_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D riverbed_surface : filter_linear_mipmap_anisotropic, repeat_enable;
// Set by water_look.gd: only High water shows the submerged bed.
uniform bool riverbed_detail = true;
// Local water surface from the water field (terrain_layer.gd binds it).
uniform sampler2D field_a : filter_linear, repeat_disable;
// Compatibility leaves materials about 13 texture units after its own; this shader
// already uses 13 there, so wet memory is a Forward+ feature.
#if CURRENT_RENDERER != RENDERER_COMPATIBILITY
uniform sampler2D field_b : filter_linear, repeat_disable;
#endif
uniform vec4 field_rect = vec4(-160.0, -160.0, 520.0, 520.0);
uniform bool field_bound = false;
varying vec3 world;
varying vec3 terrain_normal;
float hash(vec2 p) { vec3 a=fract(vec3(p.xyx)*0.1031); a+=dot(a,a.yzx+33.33); return fract((a.x+a.y)*a.z); }
float noise(vec2 p) {
	vec2 i=floor(p),f=fract(p); f=f*f*(3.0-2.0*f);
	return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);
}
void vertex() {
	world=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;
	terrain_normal=normalize(MODEL_NORMAL_MATRIX*NORMAL);
}
void fragment() {
	// Real per-plot excavation geometry fills this reserved cut-out.
	if(world.x>=138.0 && world.x<148.0 && world.z>=100.0 && world.z<110.0) { discard; }
	float macro=noise(world.xz*0.047)*0.65+noise(world.xz*0.16)*0.35;
	float patch=noise(world.xz*0.37+vec2(macro*3.0));
	float meadow_lod=smoothstep(30.0,115.0,distance(CAMERA_POSITION_WORLD,world));
	// Baked blade relief at 2.5m repeat; macro moisture prevents a tiled lawn.
	vec2 uv=world.xz*0.4;
	vec4 grass=texture(grass_color,uv);
	vec4 gs=texture(grass_surface,uv);
	vec2 rotated=vec2(-uv.y,uv.x)*0.731+vec2(0.37,0.61);
	grass=mix(grass,texture(grass_color,rotated),0.35);
	vec4 alternate=texture(grass_surface,rotated);
	alternate.rg=vec2(alternate.g,1.0-alternate.r);
	gs=mix(gs,alternate,0.35);
	vec4 soil=texture(soil_color,uv*0.83);
	vec4 ss=texture(soil_surface,uv*0.83);
	float shore=COLOR.r;
	float river=1.0-smoothstep(75.0,100.0,world.x);
	// The bank strip widens and narrows along the river instead of a constant band.
	float bank_shift=(noise(world.xz*0.085+vec2(7.3,1.9))-0.5)*0.16*river;
	// River turf reaches a narrow soil bank, instead of a broad gravel beach.
	float gravel=smoothstep(mix(0.035,0.28,river)+bank_shift,mix(0.28,0.49,river)+bank_shift,shore+0.03*(patch-0.5));
	float bare=smoothstep(0.66,0.88,macro+patch*0.10)*0.12*(1.0-meadow_lod);
	float blend=max(gravel,bare);
	vec3 vegetation=grass.rgb*mix(vec3(0.78,0.91,0.70),vec3(0.93,0.98,0.80),macro)*(0.96+patch*0.08);
	// A separate metre-scale meadow pattern replaces subpixel blade detail.
	// Preserve mipmaps: sharpening distant blades would reintroduce shimmer.
	vec3 meadow=texture(meadow_color,world.xz/32.0).rgb*vec3(0.86,0.93,0.78);
	vegetation=mix(vegetation,meadow,meadow_lod)*meadow_tint;
	// One baked, domain-warped coverage field; no extra geometry or runtime scatter.
	vec4 mosaic=texture(ground_mosaic,(world.xz+vec2(160.0))/520.0);
	float green_shift=(mosaic.a-0.5)*ground_detail_amount*mix(0.36,0.16,meadow_lod);
	vegetation*=vec3(1.0+green_shift*0.7,1.0+green_shift,1.0+green_shift*0.6);
	float bank_soil=river*smoothstep(0.20+bank_shift,0.42+bank_shift,shore);
	// Water surface here: far below the ground away from water, so no bed or splash.
	float level=field_bound?texture(field_a,(world.xz-field_rect.xy)/field_rect.zw).r:-0.12;
	// Tall gorge walls show rock, dry above the splash zone; low banks stay earth.
	float above=world.y-level;
	float cliff=smoothstep(0.6,1.3,above)*smoothstep(0.2,0.5,1.0-abs(normalize(terrain_normal).y));
	bank_soil*=1.0-cliff;
	vec3 sediment=soil.rgb*mix(vec3(1.0),vec3(0.46,0.38,0.30),bank_soil);
	// Subtle horizontal sediment layers on the steeper bank faces.
	sediment*=1.0-bank_soil*0.10*(0.5+0.5*sin(world.y*42.0+macro*4.0));
	vec3 color=mix(vegetation,sediment,blend);
	vec4 detail=mix(gs,ss,blend);
	detail=mix(detail,vec4(0.5,0.5,0.92,0.96),meadow_lod*(1.0-blend));
	float inland=(1.0-gravel)*(1.0-bank_soil)*ground_detail_amount;
	float ragged=(patch-0.5)*0.16*(1.0-meadow_lod);
	// Fine detail fades with distance, while restrained material patches persist.
	float dirt_patch=smoothstep(0.08,0.78,mosaic.r+ragged)*inland*mix(0.74,0.23,meadow_lod);
	// Trodden paths (vertex colour green): the coves' ways down to the western river.
	dirt_patch=max(dirt_patch,COLOR.g*(0.75+0.25*patch));
	float gravel_patch=smoothstep(0.14,0.84,mosaic.g+ragged)*inland*mix(0.65,0.18,meadow_lod);
	if(dirt_patch>0.001) {
		vec4 dirt=texture(dirt_color,uv*0.91);
		vec4 ds=texture(dirt_surface,uv*0.91);
		color=mix(color,dirt.rgb*vec3(0.74,0.70,0.63),dirt_patch);
		detail=mix(detail,ds,dirt_patch);
	}
	color=mix(color,soil.rgb*vec3(0.62,0.64,0.61),gravel_patch);
	detail=mix(detail,ss,gravel_patch);
	float slope=1.0-abs(normalize(terrain_normal).y);
	float rock=max(smoothstep(0.09,0.38,slope),smoothstep(6.0,20.0,world.y)*smoothstep(0.35,0.7,patch));
	rock=max(rock,smoothstep(0.18,0.85,mosaic.b+ragged)*inland*mix(0.52,0.12,meadow_lod));
	rock*=1.0-bank_soil; // Cut river banks expose earth, not grey cliff rock.
	if(rock>0.01) {
		vec3 weights=pow(abs(terrain_normal),vec3(4.0)); weights/=max(dot(weights,vec3(1)),0.001);
		vec3 stone=texture(rock_color,world.zy*0.22).rgb*weights.x+texture(rock_color,world.xz*0.22).rgb*weights.y+texture(rock_color,world.xy*0.22).rgb*weights.z;
		color=mix(color,stone*(0.66+macro*0.25),rock);
		detail=mix(detail,texture(rock_surface,world.xz*0.22),rock);
	}
	float bed=smoothstep(level-0.01,level-0.30,world.y);
	// Gravel spills onto the exposed bank in patches.
	float bank_gravel=bank_soil*smoothstep(0.50,0.80,noise(world.xz*0.21+vec2(macro*2.3,4.1)))*(1.0-bed);
	if(bank_gravel>0.001) {
		vec2 buv=world.xz/1.25;
		color=mix(color,texture(riverbed_color,buv).rgb*vec3(1.04,1.02,0.97),bank_gravel);
		detail=mix(detail,texture(riverbed_surface,buv),bank_gravel);
	}
	float wet=smoothstep(0.28,0.58,shore)*(1.0-smoothstep(0.35,1.1,above));
	// Ground the water covered recently stays dark and glossy while it dries (the water
	// field's wet memory, from a simulation's falling levels or floods).
#if CURRENT_RENDERER != RENDERER_COMPATIBILITY
	float memory=field_bound?texture(field_b,(world.xz-field_rect.xy)/field_rect.zw).a:0.0;
	wet=max(wet,memory*(1.0-smoothstep(0.3,2.5,above)));
#endif
	// Splash line: the few centimetres of bank above the water stay darker and glossier.
	float splash=(1.0-smoothstep(level,level+0.10+0.03*patch,world.y))*(1.0-bed)*river;
	ALBEDO=color*mix(1.0,0.53,wet)*mix(1.0,0.78,splash);
	// Submerged bed below the water surface. Only High water shows it; Standard's
	// opaque water covers it, so Standard skips this work.
	if(bed>0.001 && riverbed_detail) {
		// Mixed pebbles at two sizes, sorted by a broad field: cobbles where the
		// current is strong, finer gravel elsewhere, silt settling in patches and in
		// deep pools, and a little algae on the slower, deeper stones.
		vec2 coarse_uv=world.xz/1.25;
		vec2 fine_uv=vec2(-world.z,world.x)/0.62+vec2(0.37,0.11);
		float sorting=smoothstep(0.35,0.65,noise(world.xz*0.19+vec2(macro*2.1,patch)));
		vec3 pebbles=mix(texture(riverbed_color,fine_uv).rgb,texture(riverbed_color,coarse_uv).rgb,sorting);
		float below=level-world.y;
		float silt=clamp(smoothstep(0.60,0.86,noise(world.xz*0.33+vec2(3.7,1.9)))*0.85+smoothstep(1.0,2.0,below)*0.75,0.0,1.0);
		vec3 bed_color=mix(pebbles,soil.rgb*vec3(0.56,0.50,0.42),silt*0.85);
		bed_color=mix(bed_color,bed_color*vec3(0.62,0.80,0.50),smoothstep(0.45,0.85,patch)*0.45*smoothstep(0.3,0.9,below));
		ALBEDO=mix(ALBEDO,bed_color*0.80,bed);
		vec4 pebble_surface=mix(texture(riverbed_surface,fine_uv),texture(riverbed_surface,coarse_uv),sorting);
		detail=mix(detail,mix(pebble_surface,vec4(0.5,0.5,0.9,0.9),silt*0.85),bed);
	}
	// Linear-luminance-preserving desaturation; shared by all ground LODs.
	ALBEDO=mix(vec3(dot(ALBEDO,vec3(0.2126,0.7152,0.0722))),ALBEDO,look_saturation);
	ROUGHNESS=mix(detail.b,0.36,wet);
	AO=detail.a;
	SPECULAR=mix(0.25,0.55,wet);
	// Mipmaps preserve mean colour; fade relief before subpixel sparkle.
	float relief=1.0-smoothstep(40.0,135.0,distance(CAMERA_POSITION_WORLD,world));
	vec2 gradient=(detail.rg*2.0-1.0)*relief*0.65;
	vec3 n=normalize(terrain_normal+vec3(gradient.x,0,gradient.y));
	NORMAL=normalize((VIEW_MATRIX*vec4(n,0)).xyz);
}
