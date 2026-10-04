shader_type spatial;
// Bark of the valley's trees (tree_library.gd). COLOR.r is the species (id/8), COLOR.g
// the limb (0 trunk and roots, 0.5 branch, 1 twig); UV.x runs around the limb (0-1),
// UV.y along it (metres), UV2.x is the radius here and UV2.y the limb's radius at its
// base. The pattern is drawn in cells laid around the limb, a whole number of them
// (set by the base radius), so it wraps without a seam and spreads as the limb tapers,
// as bark does. Relief comes from the pattern's height through screen-space derivatives.
// Colours are linear albedo.
render_mode cull_back;
// Near the camera, limbs fade out as the leaves do (tree_leaves.gdshader).
uniform vec2 near_fade = vec2(1.5,3.0);
varying vec2 bark_uv;
varying float around;
varying float species;
varying float limb;
varying float height;
// Default lighting, with the clouds' shadows on the sun (sunlight.gdshaderinc).
#include "res://shaders/sunlight.gdshaderinc"

float hash1(vec2 p) {
	return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);
}
vec2 hash2(vec2 p) {
	return fract(sin(vec2(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3))))*43758.5453);
}
// Value noise wrapping every `period` cells across.
float noise(vec2 p,float period) {
	vec2 i=floor(p);
	vec2 f=fract(p);
	f=f*f*(3.0-2.0*f);
	float x0=mod(i.x,period);
	float x1=mod(i.x+1.0,period);
	return mix(mix(hash1(vec2(x0,i.y)),hash1(vec2(x1,i.y)),f.x),mix(hash1(vec2(x0,i.y+1.0)),hash1(vec2(x1,i.y+1.0)),f.x),f.y);
}
// Cells wrapping every `period` across: x the distance to the cell's heart, y to its
// border (the crack between plates).
vec2 cells(vec2 p,float period) {
	vec2 n=floor(p);
	vec2 f=fract(p);
	vec2 near_g=vec2(0.0);
	vec2 near_r=vec2(0.0);
	float best=8.0;
	for(int j=-1;j<=1;j++) {
		for(int i=-1;i<=1;i++) {
			vec2 g=vec2(float(i),float(j));
			vec2 o=hash2(vec2(mod(n.x+g.x,period),n.y+g.y));
			vec2 r=g+o-f;
			float d=dot(r,r);
			if(d<best) { best=d; near_r=r; near_g=g; }
		}
	}
	float border=8.0;
	for(int j=-2;j<=2;j++) {
		for(int i=-2;i<=2;i++) {
			vec2 g=near_g+vec2(float(i),float(j));
			vec2 o=hash2(vec2(mod(n.x+g.x,period),n.y+g.y));
			vec2 r=g+o-f;
			if(dot(near_r-r,near_r-r)>0.00001) border=min(border,dot(0.5*(near_r+r),normalize(r-near_r)));
		}
	}
	return vec2(sqrt(best),border);
}

void vertex() {
	// Metres around at the base radius, and along.
	bark_uv=vec2(UV.x*6.2831853*max(UV2.y,0.004),UV.y);
	around=6.2831853*max(UV2.y,0.004);
	species=COLOR.r*8.0;
	limb=COLOR.g;
	height=VERTEX.y;
	sun_clouds=cloud_transmittance((MODEL_MATRIX*vec4(VERTEX,1.0)).xyz);
}

float grain(float width,float tall) {
	float period=max(3.0,floor(around/width+0.5));
	return noise(vec2(bark_uv.x/around*period,bark_uv.y/tall),period);
}
// How much of a pattern `width` metres across survives at this pixel size: fine bark
// averages out rather than aliasing into salt and pepper.
float resolved(float width) {
	return 1.0-smoothstep(width*0.2,width*0.6,fwidth(bark_uv.y)+fwidth(bark_uv.x));
}
// Bark laid in cells `width` metres across and `tall` metres along, their edges wandering
// by `warp` cells so plates are irregular.
vec2 plates(float width,float tall,float warp) {
	float period=max(3.0,floor(around/width+0.5));
	vec2 p=vec2(bark_uv.x/around*period,bark_uv.y/tall);
	p.x+=(grain(width*2.3,tall*0.9)-0.5)*warp;
	p.y+=(grain(width*1.7,tall*0.6)-0.5)*warp*0.5;
	return cells(p,period);
}

void fragment() {
	sun_specular=0.5;
	int kind=int(species+0.5);
	// Relief fades out where pixels grow larger than it.
	float fade=1.0-smoothstep(15.0,50.0,-VERTEX.z);
	vec3 light_bark;
	vec3 dark_bark;
	float depth;
	float h;
	float rough=0.92;
	if(kind==0) {
		// Oak: deep cracks between blocky, vertically drawn plates.
		// Deep fissures meandering up the trunk, merging and parting (where a noise drawn
		// out along the trunk crosses its middle), with the odd crack across a ridge.
		// d: how far into a ridge (0 in a fissure); ridges are rounded right across.
		float f1=grain(0.05,0.3)+(grain(0.025,0.1)-0.5)*0.3;
		float d=abs(f1-0.5);
		float across=(1.0-smoothstep(0.0,0.05,abs(grain(0.1,0.05)-0.5)))*step(0.62,grain(0.25,0.35));
		h=sqrt(clamp(d/0.28,0.0,1.0))*(1.0-across*0.6)*mix(0.8,1.0,grain(0.012,0.2));
		h=mix(0.62,h,resolved(0.05));
		light_bark=vec3(0.17,0.13,0.095);
		dark_bark=vec3(0.035,0.027,0.02);
		depth=0.03;
	} else if(kind==1) {
		// Maple: shallow fissures between long, flat plates.
		// Shallow fissures, long and nearly parallel, between flat grey ridges.
		float f1=grain(0.06,0.5)+(grain(0.03,0.15)-0.5)*0.25;
		h=mix(0.3,1.0,sqrt(clamp(abs(f1-0.5)/0.22,0.0,1.0)))*mix(0.85,1.0,grain(0.03,0.05));
		h=mix(0.75,h,resolved(0.06));
		light_bark=vec3(0.2,0.17,0.135);
		dark_bark=vec3(0.045,0.038,0.03);
		depth=0.012;
	} else if(kind==2) {
		// Birch: white with dark lenticel dashes, a black fissured foot.
		float dash=smoothstep(0.8,0.86,grain(0.09,0.012))*smoothstep(0.4,0.65,grain(0.3,0.06))*resolved(0.03);
		float scar=smoothstep(0.8,0.88,1.0-plates(0.45,0.1,0.8).x)*smoothstep(0.5,0.75,grain(0.6,1.2));
		float foot=smoothstep(2.4,0.5,height+grain(0.3,0.4)*0.9)*(1.0-limb);
		float f1=grain(0.04,0.2)+(grain(0.02,0.08)-0.5)*0.35;
		float ridge=sqrt(clamp(abs(f1-0.5)/0.25,0.0,1.0));
		h=1.0-dash*0.7-scar*0.8-foot*(1.0-mix(0.4,ridge,resolved(0.04)));
		light_bark=mix(vec3(0.73,0.71,0.62),vec3(0.09,0.038,0.026),smoothstep(0.6,1.0,limb));
		dark_bark=vec3(0.025,0.022,0.02);
		depth=mix(0.002,0.022,foot);
		rough=0.8;
	} else if(kind==3) {
		// Elm: deep, interlacing corky ridges.
		// Interlacing corky ridges: fissures meet and part more often than the oak's.
		float f1=grain(0.035,0.16)+(grain(0.02,0.08)-0.5)*0.4;
		h=sqrt(clamp(abs(f1-0.5)/0.26,0.0,1.0))*mix(0.72,1.0,grain(0.015,0.1));
		h=mix(0.6,h,resolved(0.035));
		light_bark=vec3(0.16,0.12,0.085);
		dark_bark=vec3(0.035,0.026,0.019);
		depth=0.026;
	} else if(kind==4) {
		// Poplar: smooth grey-green with dark diamonds, furrowed at the foot.
		float diamond=smoothstep(0.62,0.7,1.0-plates(0.12,0.1,0.3).x)*smoothstep(0.5,0.7,grain(0.2,0.3));
		float foot=smoothstep(3.0,0.8,height)*(1.0-limb);
		vec2 c=plates(0.07,0.25,1.3);
		h=1.0-diamond*0.75*resolved(0.12)-foot*(1.0-mix(0.5,smoothstep(0.03,0.25,c.y),resolved(0.07)));
		light_bark=vec3(0.305,0.314,0.246);
		dark_bark=vec3(0.04,0.04,0.033);
		depth=mix(0.004,0.022,foot);
		rough=0.85;
	} else if(kind==5) {
		// Spruce: small reddish scales.
		vec2 c=plates(0.045,0.05,0.6);
		h=mix(0.7,smoothstep(0.02,0.16,c.y)*mix(0.7,1.0,c.x),resolved(0.045));
		light_bark=vec3(0.155,0.075,0.045);
		dark_bark=vec3(0.04,0.022,0.015);
		depth=0.008;
	} else {
		// Fir: smooth grey with resin blisters, cracking only at the foot (lighter, it read
		// as a birch's once the lowest quarter of the trunk stood bare).
		float blister=smoothstep(0.75,0.85,1.0-plates(0.05,0.05,0.3).x);
		float foot=smoothstep(3.0,0.5,height)*(1.0-limb);
		h=0.85+blister*0.15-foot*(1.0-smoothstep(0.02,0.2,plates(0.08,0.2,1.2).y))*0.6;
		light_bark=vec3(0.15,0.142,0.12);
		dark_bark=vec3(0.05,0.045,0.036);
		depth=0.005+foot*0.012;
		rough=0.8;
	}
	// Conifer branches live in their fronds' shade.
	if(kind>=5) light_bark*=mix(1.0,0.45,smoothstep(0.2,0.5,limb));
	// Far away, a trunk's mean tone sits darker than its lit ridges.
	light_bark*=mix(1.0,0.8,1.0-fade);
	// Branches are smoother than the trunk; twigs smoother still.
	depth*=mix(1.0,0.35,smoothstep(0.2,0.6,limb))*(1.0-smoothstep(0.7,1.0,limb));
	vec3 bark=mix(dark_bark,light_bark,h);
	bark=mix(bark,mix(dark_bark,light_bark,0.55)*0.9,smoothstep(0.7,1.0,limb)*float(kind!=2));
	// Pale lichen on the broadleaves' older bark, moss at the foot.
	float old=(1.0-limb)*float(kind==0 || kind==1 || kind==3);
	float lichen=smoothstep(0.72,0.8,grain(0.3,0.5))*smoothstep(0.5,0.9,h)*old;
	bark=mix(bark,vec3(0.305,0.342,0.223)*mix(0.7,1.0,h),lichen*0.35);
	float moss=smoothstep(1.3,0.1,height)*smoothstep(0.35,0.6,grain(0.2,0.25))*(1.0-limb)*float(kind!=2 && kind!=4);
	bark=mix(bark,vec3(0.045,0.08,0.01)*mix(0.7,1.1,h),moss*0.85);
	// Far away, the bark keeps its mean tone (fissures included) and a few long streaks.
	bark*=mix(0.9,1.0,grain(0.12,1.6))*mix(1.0,0.85,smoothstep(1.2,0.0,height)*(1.0-limb));
	float relief=mix(0.6,h,fade)*depth*fade;
	vec3 dpx=dFdx(VERTEX);
	vec3 dpy=dFdy(VERTEX);
	vec3 r1=cross(dpy,NORMAL);
	vec3 r2=cross(NORMAL,dpx);
	float det=dot(dpx,r1);
	vec3 grad=sign(det)*(dFdx(relief)*r1+dFdy(relief)*r2);
	NORMAL=normalize(abs(det)*NORMAL-grad);
	// Rain darkens bark (weather.gd).
	ALBEDO=bark*mix(1.0,0.65,rain_wetness);
	// Conifer limbs fade with their fronds (tree_leaves.gdshader), from further out.
	vec2 fade_band=kind>=5 && limb>0.25 ? vec2(3.0,5.0) : near_fade;
	float near=smoothstep(fade_band.x,fade_band.y,-VERTEX.z);
	float dither=fract(52.9829189*fract(dot(FRAGCOORD.xy,vec2(0.06711056,0.00583715))));
	ALPHA=step(1.0-near,dither);
	ALPHA_SCISSOR_THRESHOLD=0.5;
	ROUGHNESS=mix(rough,0.7,moss)*mix(1.0,0.75,rain_wetness);
	AO=mix(0.35,1.0,h);
	AO_LIGHT_AFFECT=0.4;
}
