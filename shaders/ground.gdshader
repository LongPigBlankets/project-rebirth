shader_type spatial;
uniform bool quarry_surface = false;
uniform bool has_shafts = false;
uniform sampler2D shaft_openings : filter_nearest, repeat_disable;
uniform vec4 dynamic_water_rect = vec4(0.0);
uniform vec3 meadow_tint=vec3(0.43,0.64,0.56);
uniform float look_saturation : hint_range(0.0,1.0) = 1.0;
uniform float ground_detail_amount : hint_range(0.0,1.0) = 1.0;
uniform sampler2D ground_mosaic : filter_linear_mipmap, repeat_disable;
uniform sampler2D dirt_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D grass_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D meadow_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D soil_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rock_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
// Pack relief, roughness and AO maps to leave texture units for Compatibility lighting.
uniform sampler2DArray surface_maps : filter_linear_mipmap_anisotropic, repeat_enable;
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
	if (has_shafts && !quarry_surface) {
		vec2 grid=world.xz*0.5;
		ivec2 tile=ivec2(floor(grid))+ivec2(50,25);
		if(all(greaterThanEqual(tile,ivec2(0))) && all(lessThan(tile,textureSize(shaft_openings,0)))) {
			vec4 bounds=texelFetch(shaft_openings,tile,0);
			vec2 p=fract(grid);
			if(all(greaterThanEqual(p,bounds.xy)) && all(lessThan(p,bounds.zw))) discard;
		}
	}
	if(world.x>=dynamic_water_rect.x && world.z>=dynamic_water_rect.y && world.x<dynamic_water_rect.z && world.z<dynamic_water_rect.w) discard;
	// Real per-plot excavation geometry fills this reserved cut-out.
	if(world.x>=138.0 && world.x<148.0 && world.z>=100.0 && world.z<110.0) { discard; }
	float macro=noise(world.xz*0.047)*0.65+noise(world.xz*0.16)*0.35;
	float patch=noise(world.xz*0.37+vec2(macro*3.0));
	float meadow_lod=smoothstep(30.0,115.0,distance(CAMERA_POSITION_WORLD,world));
	// Baked blade relief at 2.5m repeat; macro moisture prevents a tiled lawn.
	vec2 uv=world.xz*0.4;
	vec4 grass=texture(grass_color,uv);
	vec4 gs=texture(surface_maps,vec3(uv,0.0));
	vec2 rotated=vec2(-uv.y,uv.x)*0.731+vec2(0.37,0.61);
	grass=mix(grass,texture(grass_color,rotated),0.35);
	vec4 alternate=texture(surface_maps,vec3(rotated,0.0));
	alternate.rg=vec2(alternate.g,1.0-alternate.r);
	gs=mix(gs,alternate,0.35);
	vec4 soil=texture(soil_color,uv*0.83);
	vec4 ss=texture(surface_maps,vec3(uv*0.83,1.0));
	float shore=COLOR.r;
	float river=1.0-smoothstep(75.0,100.0,world.x);
	// River turf reaches a narrow soil bank, instead of a broad gravel beach.
	float gravel=smoothstep(mix(0.035,0.28,river),mix(0.28,0.49,river),shore+0.03*(patch-0.5));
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
	float bank_soil=river*smoothstep(0.20,0.42,shore);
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
	float gravel_patch=smoothstep(0.14,0.84,mosaic.g+ragged)*inland*mix(0.65,0.18,meadow_lod);
	if(dirt_patch>0.001) {
		vec4 dirt=texture(dirt_color,uv*0.91);
		vec4 ds=texture(surface_maps,vec3(uv*0.91,3.0));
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
		detail=mix(detail,texture(surface_maps,vec3(world.xz*0.22,2.0)),rock);
	}
	if (quarry_surface && COLOR.g>0.001) {
		vec3 rock_face=texture(rock_color,vec2(world.x+world.z,world.y)*0.8).rgb;
		float layer=0.85+0.15*sin(world.y*28.0+2.0*macro+noise(world.xz*2.0));
		vec3 floor_dust=mix(soil.rgb,texture(dirt_color,uv).rgb,0.62)*vec3(1.12,1.03,0.88);
		color=mix(color,mix(floor_dust,rock_face*layer,smoothstep(0.08,0.48,slope)),COLOR.g);
	}
	float wet=smoothstep(0.28,0.58,shore);
	ALBEDO=color*mix(1.0,0.53,wet);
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
