uniform sampler2D cliff_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D fracture : filter_linear_mipmap_anisotropic, repeat_enable;

// Material coordinates stay in metres. Project joints onto all three planes
// so a vertical wall has the same definition as the rock on its lip.
vec2 broken_stone(vec3 q, vec3 w, out vec3 tilt) {
	vec4 x=texture(fracture,q.zy);
	vec4 y=texture(fracture,q.xz);
	vec4 z=texture(fracture,q.xy);
	tilt=(vec3(0.,x.g-.5,x.r-.5)*w.x+vec3(y.r-.5,0.,y.g-.5)*w.y+vec3(z.r-.5,z.g-.5,0.)*w.z)*2.;
	return x.ba*w.x+y.ba*w.y+z.ba*w.z;
}

vec3 granite_face(vec3 q, vec3 w) {
	return texture(cliff_color,q.zy).rgb*w.x+texture(cliff_color,q.xz).rgb*w.y+texture(cliff_color,q.xy).rgb*w.z;
}

// Linear reflectance. Cool, dark basalt through weathered grey to pale
// feldspar. Keep the brightest rock a little below the snow in full sun.
vec3 mineral_colour(float value) {
	vec3 base=mix(vec3(.006,.007,.009),vec3(.054,.063,.073),smoothstep(.03,.38,value));
	base=mix(base,vec3(.154,.151,.139),smoothstep(.33,.68,value));
	return mix(base,vec3(.435,.425,.39),smoothstep(.64,.99,value));
}

// The leading component is shared by the rock wall and its projecting
// ledges. The other two carry fault cavities and thin mineral inclusions.
vec3 strata(vec3 pos, float fold, float shear, float macro) {
	float along=dot(pos.xz,vec2(.83,.54));
	float level=pos.y+dot(pos.xz,vec2(.096,-.049))+23.*fold+8.*shear;
	float seam=noise(vec2(along*.031-.004*pos.y,level*.009)+.27*shear);
	float joint=1.-smoothstep(.012,.075,abs(seam-.49)+.043*(macro-.5));
	float bed=level+12.*smoothstep(.42,.56,seam)+4.*macro;
	float band=noise(vec2(.016*along,.034*bed)+vec2(.27*shear,.11*macro));
	float vein=noise(vec2(.037*along,.21*bed)+macro*.51);
	float spur=noise(pos.xz*.031+vec2(.14,.08)*seam+vec2(.003,-.001)*pos.y);
	float tone=.465+.39*(band-.5)+.52*(spur-.5)+.36*(fold-.5)+.15*(vein-.5);
	return vec3(tone, joint, vein);
}
