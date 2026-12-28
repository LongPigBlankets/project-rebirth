shader_type spatial;

#include "res://shaders/sunlight.gdshaderinc"

// Surface grain stays attached to the pump linkage. Vertex colours carry the
// larger wear patches and the original paint, masonry and safety markings.
uniform bool yard = false;
uniform bool sheet = false;
uniform bool aged = false;
// Set by scripts/shared_finish.gd. bare_iron turns safety yellow and olive paint to iron, for modules older than
// either; faded washes bright paint out towards grey.
uniform bool bare_iron = false;
uniform float faded = 0.0;
uniform bool polished = false;
#include "res://shaders/industrial_detail.gdshaderinc"
// Opaque building meshes carry original metalness and roughness in UV0.
uniform bool packed_finish = false;
varying vec3 local;
varying vec3 axis;

float speck(vec2 p) {
	vec3 a = fract(vec3(p.xyx) * 0.1031);
	a += dot(a, a.yzx + 33.33);
	return fract((a.x + a.y) * a.z);
}

float mottling(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float grain = mix(mix(speck(i), speck(i+vec2(1,0)),f.x),
		mix(speck(i+vec2(0,1)),speck(i+vec2(1,1)),f.x),f.y) - 0.5;
	return grain * (1.0 - smoothstep(0.5,1.6,length(fwidth(p))));
}

void vertex() {
	local = VERTEX;
	axis = abs(NORMAL);
	sun_clouds = cloud_transmittance((MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz);
}

void fragment() {
	vec2 face = axis.y > max(axis.x,axis.z) ? local.xz : (axis.x > axis.z ? local.zy : local.xy);
	if (sheet) face = local.xz;
	vec2 grain_uv = sheet ? face * vec2(0.65,5.2) : face;
	float patches = mottling(grain_uv*1.8) + 0.6*mottling(grain_uv*4.2 + 8.0);
	float grit = mottling(face*17.0);
	vec3 paint = COLOR.rgb;
	if (bare_iron) {
		bool yellow = paint.r > .3 && paint.g > .3 * paint.r && paint.b < .03 * paint.r + .01;
		bool olive = paint.g > .1 && paint.g < .2 && paint.g > .95 * paint.r && paint.b < .55 * paint.g;
		if (yellow || olive) paint = vec3(.105, .11, .108);
	}
	paint = mix(paint, vec3(dot(paint, vec3(.3, .59, .11))) * vec3(.95, .93, .88) * .8, faded);
	float rough = .72;
	if (polished) {
		paint *= 1.0 + .035 * patches;
	} else if (yard) {
		paint = mix(paint,vec3(.28,.268,.244),.45);
		paint *= .85 + .185*patches + .155*grit;
		// Staining around the casing, pump and receiver feet.
		vec2 d = local.xz - vec2(-8.57,-.276);
		float stain = max(1.0-length(d)/3.0,1.0-length((local.xz-vec2(.5,6.))*vec2(.49,1.))/3.);
		paint *= 1.0-.43*smoothstep(0.,.92,stain+.28*patches);
		rough = .9;
	} else {
		float streak = mottling(sheet ? face*vec2(.44,8.4) : face*vec2(4.8,.36));
		float wear = smoothstep(.22,.69,patches+.55*streak);
		paint *= .88 + .26*patches + .19*grit + .18*streak;
		if (aged) paint=mix(paint, vec3(.236,.091,.047),wear*(sheet ? .58 : .18));
		if (sheet) rough = .52+.25*wear;
		else {
			// Keep the vessels readable in full sun without fading hazard paint.
			float pale = smoothstep(.26,.52,min(paint.b,paint.r));
			paint *= 1.0 - .24*pale;
			rough -= .09*pale;
		}
	}
	if (packed_finish) {
		rough = UV.y + .06 * patches;
		int family = int(floor((1.0-COLOR.a)*16.0+.5));
		vec2 projected = axis.y > max(axis.x,axis.z) ? face : vec2(face.x,-face.y);
		industrial_detail(family,projected,VERTEX,NORMAL,paint,rough);
		if (UV.x > .35) {
			paint *= 1.08 + .045 * mottling(face * vec2(.55,9.0));
		}
	}
	ALBEDO = paint;
	METALLIC = packed_finish ? UV.x : (polished ? .55 : 0.0);
	ROUGHNESS = polished ? .21 : clamp(rough+.09*grit-rain_wetness*.24,.28,1.);
	sun_specular = packed_finish ? mix(.31,.61,UV.x) : (polished ? .58 : .32);
	SPECULAR = sun_specular;
}
