// Opaque industrial surfaces share texture sets with the valley station.
// Keep the Blender pigment. Sample the maps as scalar grain and relief only.
uniform sampler2D walkup_concrete_color : repeat_enable, filter_linear_mipmap;
uniform sampler2D walkup_concrete_normal : hint_normal, repeat_enable, filter_linear_mipmap;
uniform sampler2D bungalow_brick_color : repeat_enable, filter_linear_mipmap;
uniform sampler2D bungalow_brick_normal : hint_normal, repeat_enable, filter_linear_mipmap;
uniform sampler2D timber_grain : repeat_enable, filter_linear_mipmap;
uniform sampler2D works_sheet_color : repeat_enable, filter_linear_mipmap;
uniform sampler2D works_sheet_normal : hint_normal, repeat_enable, filter_linear_mipmap;
uniform sampler2D refinery_jacket_color : repeat_enable, filter_linear_mipmap;
uniform sampler2D refinery_jacket_normal : hint_normal, repeat_enable, filter_linear_mipmap;
uniform sampler2D refinery_alloy_color : repeat_enable, filter_linear_mipmap;
uniform sampler2D refinery_alloy_normal : hint_normal, repeat_enable, filter_linear_mipmap;
uniform sampler2D refinery_paint_color : repeat_enable, filter_linear_mipmap;
uniform sampler2D refinery_paint_normal : hint_normal, repeat_enable, filter_linear_mipmap;

// family comes from finish_channels.py. Projection in local metres keeps the
// grain anchored to moving parts without consuming another UV channel.
void industrial_detail(int family, vec2 face, vec3 pos, inout vec3 n, inout vec3 paint, inout float rough) {
	vec2 dx = dFdx(face), dy = dFdy(face);
	vec3 tx = cross(dFdy(pos), n), ty = cross(n, dFdx(pos));
	vec3 tint = vec3(.6);
	vec2 bump = vec2(.5);
	if (family == 1) {
		float scale = 4.3;
		tint = textureGrad(walkup_concrete_color,face/scale,dx/scale,dy/scale).rgb;
		bump = textureGrad(walkup_concrete_normal,face/scale,dx/scale,dy/scale).rg;
	}
	else if (family == 2) {
		float scale = 1.56;
		tint = textureGrad(bungalow_brick_color,face/scale,dx/scale,dy/scale).rgb;
		bump = textureGrad(bungalow_brick_normal,face/scale,dx/scale,dy/scale).rg;
	}
	else if (family == 3) {
		float scale = 2.6;
		tint = textureGrad(timber_grain,face/scale,dx/scale,dy/scale).rgb;
	}
	else if (family == 4) {
		float scale = 3.6;
		tint = textureGrad(works_sheet_color,face/scale,dx/scale,dy/scale).rgb;
		bump = textureGrad(works_sheet_normal,face/scale,dx/scale,dy/scale).rg;
	}
	else if (family == 5) {
		float scale = 4.8;
		tint = textureGrad(refinery_jacket_color,face/scale,dx/scale,dy/scale).rgb;
		bump = textureGrad(refinery_jacket_normal,face/scale,dx/scale,dy/scale).rg;
	}
	else if (family == 6) {
		float scale = 3.6;
		tint = textureGrad(refinery_alloy_color,face/scale,dx/scale,dy/scale).rgb;
		bump = textureGrad(refinery_alloy_normal,face/scale,dx/scale,dy/scale).rg;
	}
	else if (family == 7) {
		float scale = 2.2;
		tint = textureGrad(refinery_paint_color,face/scale,dx/scale,dy/scale).rgb;
		bump = textureGrad(refinery_paint_normal,face/scale,dx/scale,dy/scale).rg;
	}
	float variation = dot(tint,vec3(.299,.587,.114))-.6;
	paint *= 1.0 + .48 * variation;
	rough -= .10 * variation;
	vec3 t = tx*dx.x+ty*dy.x;
	vec3 b = tx*dx.y+ty*dy.y;
	float inv = inversesqrt(max(max(dot(t,t),dot(b,b)),1e-12));
	float fade = 1.0-smoothstep(.035,.39,max(length(dx),length(dy)));
	n = normalize(n+((2.*bump.x-1.)*t-(2.*bump.y-1.)*b)*inv*.48*fade);
}
