shader_type spatial;
// The valley's stones (rock_library.gd shapes): meadow stones, hill outcrops and river
// boulders. Each stone takes its own tone from a small palette of local rock (grey
// granite, warm grey, brown sandstone), with crystalline grain from the rock texture,
// crevices darkened where the shape sinks in (vertex colour R), pale lichen crusts and a
// few orange ones on the faces open to the sky, moss on tops and in the damp at the foot
// (vertex colour B is the height up the stone), and a darker, glossier skin where water
// reaches (the water field, when bound). Stones on a building's footprint are hidden.
uniform sampler2D rock_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
// Where buildings stand (terrain_layer.gd); unbound (hill outcrops) or outside its area,
// nothing is cleared.
uniform sampler2D building_clearings : hint_default_black, filter_nearest, repeat_disable;
uniform sampler2D field_a : filter_linear, repeat_disable;
uniform vec4 field_rect = vec4(-160.0, -160.0, 520.0, 520.0);
uniform bool field_bound = false;
// How much moss and lichen: meadow stones carry both, outcrops more lichen, river
// boulders more moss.
uniform float lichen_amount = 1.0;
uniform float moss_amount = 1.0;
uniform float fade_start = 180.0;
uniform float fade_end = 220.0;
// Share of the stones in dark basalt (the rest granite, pale and warm grey, sandstone).
uniform float basalt_share = 0.1;
varying vec3 world;
varying vec3 world_normal;
varying vec3 tone;
varying vec4 shape;
varying float seed;
// Default lighting, with the clouds' shadows on the sun; the crowns' shade over the ground.
#include "res://shaders/sunlight.gdshaderinc"
#include "res://shaders/canopy.gdshaderinc"
varying float stone_canopy;

float hash(vec2 p) { vec3 a=fract(vec3(p.xyx)*0.1031); a+=dot(a,a.yzx+33.33); return fract((a.x+a.y)*a.z); }
float noise(vec2 p) {
	vec2 i=floor(p); vec2 f=fract(p); f=f*f*(3.0-2.0*f);
	return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);
}
// Noise over the stone's surface, blended across the three axes as the texture is.
float surface_noise(vec3 p,vec3 w) {
	return noise(p.zy)*w.x+noise(p.xz)*w.y+noise(p.xy)*w.z;
}

void vertex() {
	vec3 origin=MODEL_MATRIX[3].xyz;
	vec2 clear_uv=(origin.xz+vec2(260.0,150.0))/vec2(510.0,350.0);
	float inside=step(0.0,clear_uv.x)*step(clear_uv.x,1.0)*step(0.0,clear_uv.y)*step(clear_uv.y,1.0);
	float keep=1.0-texture(building_clearings,clear_uv).r*inside;
	keep*=1.0-smoothstep(fade_start,fade_end,distance(CAMERA_POSITION_WORLD,origin));
	VERTEX*=keep;
	world=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;
	world_normal=normalize(MODEL_NORMAL_MATRIX*NORMAL);
	seed=hash(origin.xz*1.37);
	// Grey granite, pale grey, warm grey, brown sandstone, dark basalt (linear albedo).
	float pick=hash(origin.zx*3.1);
	tone=pick<0.35 ? vec3(0.17,0.165,0.155) : pick<0.55 ? vec3(0.22,0.215,0.2) : pick<0.78 ? vec3(0.2,0.18,0.15) : pick<1.0-basalt_share ? vec3(0.21,0.16,0.11) : vec3(0.11,0.105,0.1);
	tone*=0.85+0.3*hash(origin.xz*7.7);
	shape=COLOR;
	sun_clouds=cloud_transmittance(world);
	stone_canopy=canopy_sky(origin.xz);
}

void fragment() {
	vec3 w=pow(abs(world_normal),vec3(4.0));
	w/=max(dot(w,vec3(1.0)),0.001);
	vec3 grain=texture(rock_color,world.zy*0.9).rgb*w.x+texture(rock_color,world.xz*0.9).rgb*w.y+texture(rock_color,world.xy*0.9).rgb*w.z;
	float fine=dot(grain,vec3(0.333))/0.42;
	vec3 stone=tone*mix(0.75,1.2,clamp(fine*0.5,0.0,1.0));
	// Crevices: where the shape sinks in, darker and damper.
	float sunken=clamp(shape.r*2.0-1.0,0.0,1.0);
	stone*=mix(1.0,0.82,sunken);
	float up=clamp(world_normal.y,0.0,1.0);
	// Water first: nothing grows where the water reaches, which is dark and glossy for a
	// band above the surface.
	// Only stones with the water field bound (river boulders) know where the water is.
	float level=field_bound?texture(field_a,(world.xz-field_rect.xy)/field_rect.zw).r:-100.0;
	float wet=field_bound?1.0-smoothstep(level+0.02,level+0.1,world.y):0.0;
	// Rain wets every stone (weather.gd).
	wet=max(wet,rain_wetness*0.8);
	float dry_ground=field_bound?1.0-smoothstep(level+0.2,level+0.45,world.y):0.0;
	// Lichen: small rosettes (1 to 8 cm) clustered on the faces open to the sky, a
	// little paler and greener than the stone; rare orange ones.
	float cluster=smoothstep(0.45,0.7,surface_noise(world*3.0+vec3(seed*17.0),w));
	float rosette=smoothstep(0.62,0.7,surface_noise(world*28.0+vec3(seed*9.0),w));
	float crust=rosette*cluster*smoothstep(0.1,0.5,up)*lichen_amount*(1.0-dry_ground);
	float orange=smoothstep(0.7,0.76,surface_noise(world*40.0+vec3(seed*31.0),w))*cluster*smoothstep(0.3,0.7,up)*lichen_amount*step(0.7,seed)*(1.0-dry_ground);
	stone=mix(stone,stone*vec3(1.12,1.18,1.02)+vec3(0.02,0.025,0.01),crust*0.9);
	stone=mix(stone,vec3(0.42,0.22,0.05),orange*0.55);
	// Moss: dark olive, in crevices and around the damp foot; the foot itself is darker
	// with the soil's damp.
	float foot=1.0-smoothstep(0.0,0.3,shape.b);
	stone*=mix(1.0,0.7,1.0-smoothstep(0.0,0.14,shape.b));
	float mossy=max(foot*smoothstep(0.4,0.65,surface_noise(world*2.3,w)),sunken*smoothstep(0.3,0.6,surface_noise(world*4.0+vec3(seed),w)));
	mossy=clamp(mossy*moss_amount*(1.0-wet),0.0,1.0);
	stone=mix(stone,vec3(0.045,0.065,0.02)*mix(0.7,1.2,fine),mossy*0.85);
	stone*=mix(1.0,0.55,wet);
	// Surface relief from the grain, through screen-space derivatives.
	float relief=fine*0.012*(1.0-smoothstep(10.0,30.0,-VERTEX.z));
	vec3 dpx=dFdx(VERTEX);
	vec3 dpy=dFdy(VERTEX);
	vec3 r1=cross(dpy,NORMAL);
	vec3 r2=cross(NORMAL,dpx);
	float det=dot(dpx,r1);
	vec3 grad=sign(det)*(dFdx(relief)*r1+dFdy(relief)*r2);
	NORMAL=normalize(abs(det)*NORMAL-grad);
	ALBEDO=stone;
	ROUGHNESS=mix(mix(0.88,0.96,mossy),0.35,wet);
	SPECULAR=mix(mix(0.25,0.12,mossy),0.55,wet);
	sun_specular=SPECULAR;
	float own=mix(1.0,0.72,sunken);
	AO=own*stone_canopy;
	AO_LIGHT_AFFECT=canopy_light_affect(own,stone_canopy,0.2);
}
