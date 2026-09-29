// One vertex of a tuft variant, read from the variant atlas (grass_library.gd): four
// texels per vertex; variant_first[variant*3+block] is the variant's first vertex in a
// block (block 0 serves levels 0 and 1, block 1 level 2, block 2 level 3). Shared by
// meadow.gdshader (the game) and grass_bake.gdshader (tools/bake_meadow_ground.gd).
uniform sampler2D grass_atlas : filter_nearest, repeat_disable;
uniform int variant_first[48];

struct GrassVertex {
	vec3 position; // tuft space, metres
	float bend; // wind weight
	vec3 normal;
	float phase; // the strip's flutter phase
	vec3 color; // linear albedo
	int keep; // coarsest level that keeps the strip
	int part; // blade, dry, stem, head, petal, leaf, rush, bract
	float across; // -1 left edge, 1 right edge, 0 tip
	float occlusion; // 0 deep in the tuft, 1 in the open
	vec3 side; // unit, across the strip
	float half_width; // metres
};

GrassVertex grass_vertex(int variant, int block, int index) {
	int texel=(variant_first[clamp(variant,0,15)*3+block]+index)*4;
	ivec2 at=ivec2(texel%4096,texel/4096);
	vec4 t0=texelFetch(grass_atlas,at,0);
	vec4 t1=texelFetch(grass_atlas,at+ivec2(1,0),0);
	vec4 t2=texelFetch(grass_atlas,at+ivec2(2,0),0);
	vec4 t3=texelFetch(grass_atlas,at+ivec2(3,0),0);
	int attr=int(t2.w+0.5);
	GrassVertex g;
	g.position=t0.xyz;
	g.bend=t0.w;
	g.normal=t1.xyz;
	g.phase=t1.w;
	g.color=t2.rgb;
	g.keep=attr&3;
	g.part=(attr>>2)&7;
	g.across=float((attr>>5)&3)-1.0;
	g.occlusion=float(attr>>7)/255.0;
	g.side=t3.xyz;
	g.half_width=t3.w;
	return g;
}

// Albedo of a strip on a tuft: dry spots yellow its green parts and lush ones deepen
// them (flowers and seed heads keep their colour), then the shade deep in the tuft.
vec3 grass_albedo(GrassVertex g, vec4 custom) {
	float green=(g.part==4||g.part==3||g.part==7) ? 0.0 : 1.0;
	float tint=custom.r;
	vec3 shift=tint>0.0 ? mix(vec3(1.0),vec3(1.2,1.05,0.7),tint) : mix(vec3(1.0),vec3(0.85,1.0,0.9),-tint);
	return g.color*mix(vec3(1.0),shift,green)*custom.g*mix(0.4,1.0,g.occlusion);
}

// Rounded across the strip (its edges lean outward) and a little toward the sky, so
// edge-on blades are not black.
vec3 grass_normal(GrassVertex g) {
	return normalize(mix(normalize(g.normal+g.side*g.across*0.55),vec3(0.0,1.0,0.0),0.4));
}
