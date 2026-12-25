shader_type spatial;
render_mode cull_disabled;

// UV is metres along and across a strip. UV2.x carries the lane count.
// Negative values identify pavements. Junction boxes have no lane paint.
uniform sampler2D slabs : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D tarmac : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D relief : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D wear : repeat_enable, filter_linear_mipmap_anisotropic;
varying vec2 ground;

float hash(vec2 p) {
	vec3 p3 = fract(p.xyx * vec3(.1031,.1030,.0973));
	p3 += dot(p3,p3.yzx + 33.33);
	return fract((p3.x+p3.y)*p3.z);
}
float value(vec2 p) {
	vec2 i = floor(p);
	vec2 f = smoothstep(vec2(0.),vec2(1.),fract(p));
	return mix(mix(hash(i), hash(i+vec2(1,0)),f.x),
		mix(hash(i+vec2(0,1)), hash(i+vec2(1,1)),f.x),f.y);
}
void vertex() {
	ground = (MODEL_MATRIX * vec4(VERTEX,1.)).xz;
}
void fragment() {
	float lanes = UV2.x;
	float width = lanes * 4.;
	float edge = min(UV.y, width-UV.y);
	vec2 p = ground;
	float mottling = value(p*.36);
	float grain = value(p*5.6);
	float moss = value(p*1.34);
	vec2 st = p*.137 + .11*vec2(mottling,moss*.17);
	vec3 base = texture(tarmac,st).rgb;
	vec3 coarse = texture(tarmac,mat2(vec2(.8,.6),vec2(-.6,.8))*p*.081).rgb;
	float chips = smoothstep(.06,.18,base.r);
	float noise = .56*mottling+.32*grain+.12*moss;
	vec3 asphalt = mix(base,coarse,.24+.24*mottling) * (.165+.34*noise);
	if(lanes>.5) {
		float broken = UV2.y - 1.78*mottling - .77*grain - .28*moss;
		if (broken<0.) discard;
		asphalt *= .58+.42*smoothstep(0.,1.28,broken);
		// Aggregate shows through the patched top course, particularly on the shoulders.
		vec2 repair = p/vec2(2.67,1.52);
		float patch = step(.946,hash(floor(repair))) * (1.-smoothstep(.34,.45,max(abs(fract(repair.x)-.5),abs(fract(repair.y)-.5))+.09*grain));
		asphalt *= 1.-.39*patch;
		float tracks = abs(mod(UV.y,4.)-2.);
		asphalt *= 1.0-(lanes<1.5?.29:.095)*(1.-smoothstep(.09,.61,abs(tracks-.79)));
		float margin = lanes<1.5?.51:.23;
		float verge = 1.-smoothstep(-.13,margin+.11,edge-.42*(grain-.47)-.41*(moss-.5));
		asphalt = mix(asphalt,vec3(.24,.183,.104)*(.07+.41*noise),verge*.79);
		float dash = abs(mod(UV.x+.31,7.)-3.5);
		float line = abs(mod(UV.y+2.,4.)-2.);
		float aa = clamp(fwidth(UV.y)*.65,.007,.17);
		float paint = (1.-smoothstep(.085-aa,.085+aa,line)) * step(.7,edge);
		bool centre = abs(UV.y-width*.5)<1.;
		bool yellow = lanes==4. && centre;
		if(!yellow) paint *= 1.-smoothstep(1.63,1.72,dash);
		if(lanes==6. && centre) paint=0.;
		float age = smoothstep(.34,.71,.51*grain+.26*moss+.23*mottling);
		vec3 tint = yellow ? vec3(.97,.49,.047) : vec3(.84,.79,.66);
		asphalt = mix(asphalt,tint,paint*(.07+.41*age)*(.37+.63*chips));
	}
	if (lanes<-.5) {
		if (lanes < -1.5) {
			// UV2.y is signed distance in metres to the overgrown apron edge.
			float margin = UV2.y + 5.1*(mottling-.5) + 1.81*(moss-.5) + .87*(grain-.5);
			if (margin < 0.) discard;
		}
		vec2 q = p + vec2(.026*grain,.014*moss);
		vec2 joint = abs(fract(q*.5)-.5);
		float line = smoothstep(.46,.5,max(joint.x,joint.y));
		asphalt = texture(slabs,p*.237).rgb*(.34+.16*noise+.09*hash(floor(q*.5)))*(1.-.54*line);
		if (lanes < -1.5) {
			float stains = smoothstep(.33,.73,noise);
			asphalt *= mix(vec3(.62,.62,.51),vec3(.96),stains);
		}
	}
	ALBEDO = asphalt;
	NORMAL_MAP = texture(relief,st).rgb;
	NORMAL_MAP_DEPTH = .72;
	ROUGHNESS = .65+.29*texture(wear,st).r;
}
