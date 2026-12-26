shader_type spatial;
instance uniform bool earthen_rampart = false;
// Global tint over the baked meadow (tools/bake_meadow_ground.gd); neutral by default.
uniform vec3 meadow_tint=vec3(1.0,1.0,1.0);
uniform float look_saturation : hint_range(0.0,1.0) = 1.0;
// Far meadow seen from a low camera: how strongly its clumps and tussocks mottle it (0 for
// none), and how low the camera is (grass_batch.gd: 1 near the ground, 0 from 40 m up).
uniform float far_mottle = 1.0;
uniform float low_camera = 0.0;
uniform float ground_detail_amount : hint_range(0.0,1.0) = 1.0;
uniform sampler2D ground_mosaic : filter_linear_mipmap, repeat_disable;
uniform sampler2D dirt_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D dirt_surface : filter_linear_mipmap_anisotropic, repeat_enable;
// The meadow: the game's own tufts baked from above (tools/bake_meadow_ground.gd), one layer per
// family (meadow, dry, sward, flowers, rank), tiling every meadow_tile metres, and where
// each family grows (R dry, G sward, B flowers, A rank; grass_field.gd family_image).
uniform sampler2DArray meadow_colors : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray meadow_surfaces : filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool has_pits = false;
uniform sampler2DArray meadow_families : filter_linear, repeat_disable;
uniform vec4 families_rect = vec4(-160.0,-160.0,520.0,520.0);
uniform float meadow_tile = 3.0;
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
// Worn ground where settlers walk (WorldState.foot_traffic), half-metre squares, 0-1.
uniform sampler2D ground_wear : hint_default_black, filter_linear_mipmap, repeat_disable;
// Wild flowers over the meadow families' rect (grass_field.gd family_image): their mean
// colour, and in alpha the share of tufts in flower.
uniform sampler2D meadow_bloom : hint_default_transparent, filter_linear, repeat_disable;
// Where the tufts thin out into this ground (grass_batch.gd): the far flowers take over.
uniform vec2 tuft_vanish = vec2(44.0,110.0);
#endif
uniform vec4 field_rect = vec4(-160.0, -160.0, 520.0, 520.0);
uniform bool field_bound = false;
varying vec3 world;
varying vec3 terrain_normal;
#include "res://shaders/meadow_variation.gdshaderinc"
// Default lighting, with the clouds' shadows on the sun; the crowns' shade over the ground.
#include "res://shaders/sunlight.gdshaderinc"
#include "res://shaders/canopy.gdshaderinc"
// A texture without its repeat: a slow noise value picks one of several offsets and
// two neighbouring picks are blended, so the tile never lines up across the bed.
// Explicit gradients keep mip selection right across the jump between offsets.
// A quarter turn by a pick's whole number (0 to 3 quarters).
mat2 quarter_turn(float k) {
	float q=mod(k,4.0);
	if(q<0.5) return mat2(vec2(1.0,0.0),vec2(0.0,1.0));
	if(q<1.5) return mat2(vec2(0.0,1.0),vec2(-1.0,0.0));
	if(q<2.5) return mat2(vec2(-1.0,0.0),vec2(0.0,-1.0));
	return mat2(vec2(0.0,-1.0),vec2(1.0,0.0));
}
vec4 untiled(sampler2D s, vec2 uv, float pick, vec2 ddx, vec2 ddy) {
	float k=pick*8.0;
	float i=floor(k);
	vec4 a=textureGrad(s,uv+sin(vec2(3.0,7.0)*i),ddx,ddy);
	vec4 b=textureGrad(s,uv+sin(vec2(3.0,7.0)*(i+1.0)),ddx,ddy);
	return mix(a,b,smoothstep(0.2,0.8,k-i-0.1*dot(a-b,vec4(1.0))));
}
void vertex() {
	if (earthen_rampart) COLOR = vec4(0.0); // No river, path or marsh vertex mask.
	world=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;
	terrain_normal=normalize(MODEL_NORMAL_MATRIX*NORMAL);
	sun_clouds=cloud_transmittance(world);
}
void fragment() {
	// Real per-plot excavation geometry fills this reserved cut-out.
	if (has_pits && !earthen_rampart) {
		vec2 grid=world.xz*0.5;
		ivec2 tile=ivec2(floor(grid))+ivec2(130,75);
		if(all(greaterThanEqual(tile,ivec2(0))) && all(lessThan(tile,textureSize(meadow_families,0).xy))) {
			vec4 hole=texelFetch(meadow_families,ivec3(tile,1),0);
			vec2 p=fract(grid);
			if(all(greaterThanEqual(p,hole.xy)) && all(lessThan(p,hole.zw))) discard;
		}
	}
	if(!earthen_rampart && world.x>=138.0 && world.x<148.0 && world.z>=100.0 && world.z<110.0) { discard; }
	// Screen-space rate of change of the ground position, taken before any branch.
	vec2 wdx=dFdx(world.xz);
	vec2 wdy=dFdy(world.xz);
	float macro=meadow_macro(world.xz);
	float patch=meadow_patch(world.xz,macro);
	float view_distance=distance(CAMERA_POSITION_WORLD,world);
	float meadow_lod=smoothstep(30.0,115.0,view_distance);
	vec2 uv=world.xz*0.4;
	// The meadow's two strongest families here, the second weighed by how far it stands
	// above the third, so the mix changes smoothly wherever the ranking changes (a
	// family's share never jumps). Both are sampled the same way, without their repeat
	// (see untiled()); the surface follows the colour's blend so relief matches.
	vec2 family_uv=(world.xz-families_rect.xy)/families_rect.zw;
	vec2 family_edge=min(family_uv,vec2(1.0)-family_uv)*families_rect.zw;
	float in_meadow=smoothstep(0.0,12.0,min(family_edge.x,family_edge.y));
	vec4 family=texture(meadow_families,vec3(family_uv,0.0))*in_meadow;
	// Near the camera, where tufts show every petal and the ground between them is seen,
	// they carry the flowers themselves: the flowers family (baked from a mix of every
	// flower, so poppies under a drift of ragwort) gives way to plain meadow there, and
	// returns as the tufts keep only a petal or two a flower (grass_batch.gd LOD_BANDS).
	family.b*=smoothstep(12.0,28.0,view_distance);
	float weight[5]=float[](max(0.0,1.0-family.r-family.g-family.b-family.a),family.r,family.g,family.b,family.a);
	int first=0;
	int second=0;
	float w1=-1.0;
	float w2=-1.0;
	float w3=-1.0;
	for(int i=0;i<5;i++) {
		float w=weight[i];
		if(w>w1) { w3=w2; w2=w1; second=first; w1=w; first=i; }
		else if(w>w2) { w3=w2; w2=w; second=i; }
		else if(w>w3) w3=w;
	}
	float blend_second=0.5*smoothstep(0.1,0.5,(w2-w3)/max(w1+w2-2.0*w3,1e-4));
	vec2 muv=world.xz/meadow_tile;
	vec2 mdx=wdx/meadow_tile;
	vec2 mdy=wdy/meadow_tile;
	// Each patch of about 2 m takes the tile at its own offset and quarter turn (the bake
	// is seen from straight above, so any quarter turn is as true as another), and
	// neighbouring patches blend at their seams: from afar no period shows.
	float pick=noise(world.xz*0.45+vec2(3.1,8.7))*8.0;
	float shift=floor(pick);
	mat2 turn_a=quarter_turn(shift);
	mat2 turn_b=quarter_turn(shift+1.0);
	vec3 at_a=vec3(turn_a*muv+sin(vec2(3.0,7.0)*shift),float(first));
	vec3 at_b=vec3(turn_b*muv+sin(vec2(3.0,7.0)*(shift+1.0)),float(first));
	vec2 adx=turn_a*mdx;
	vec2 ady=turn_a*mdy;
	vec2 bdx=turn_b*mdx;
	vec2 bdy=turn_b*mdy;
	vec4 grass_a=textureGrad(meadow_colors,at_a,adx,ady);
	vec4 grass_b=textureGrad(meadow_colors,at_b,bdx,bdy);
	vec4 gs_a=textureGrad(meadow_surfaces,at_a,adx,ady);
	vec4 gs_b=textureGrad(meadow_surfaces,at_b,bdx,bdy);
	if(blend_second>0.001) {
		at_a.z=float(second);
		at_b.z=float(second);
		grass_a=mix(grass_a,textureGrad(meadow_colors,at_a,adx,ady),blend_second);
		grass_b=mix(grass_b,textureGrad(meadow_colors,at_b,bdx,bdy),blend_second);
		gs_a=mix(gs_a,textureGrad(meadow_surfaces,at_a,adx,ady),blend_second);
		gs_b=mix(gs_b,textureGrad(meadow_surfaces,at_b,bdx,bdy),blend_second);
	}
	// The surface's normal (x, z in red and green) turns back with its sample.
	gs_a.rg=(transpose(turn_a)*(gs_a.rg*2.0-1.0))*0.5+0.5;
	gs_b.rg=(transpose(turn_b)*(gs_b.rg*2.0-1.0))*0.5+0.5;
	float seam=smoothstep(0.2,0.8,pick-shift-0.1*dot(grass_a-grass_b,vec4(1.0)));
	vec4 grass=mix(grass_a,grass_b,seam);
	vec4 gs=mix(gs_a,gs_b,seam);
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
	// Mild macro moisture keeps wide views from reading as one tile; mipmaps keep the
	// mean colour of far blades without shimmer.
	vec3 vegetation=grass.rgb*meadow_variation(world.xz,macro,patch)*meadow_tint;
	// One baked, domain-warped coverage field; no extra geometry or runtime scatter.
	vec4 mosaic=texture(ground_mosaic,1.0-abs(mod((world.xz+vec2(160.0))/520.0,2.0)-1.0));
	float green_shift=(mosaic.a-0.5)*ground_detail_amount*mix(0.2,0.1,meadow_lod);
	vegetation*=vec3(1.0+green_shift*0.7,1.0+green_shift,1.0+green_shift*0.6);
	// Far off and seen low, a meadow is clumps and tussocks, their shaded sides between
	// them: the tufts that show that near the camera are gone, and the bake's own texture
	// has averaged away. Each scale of mottling fades where pixels grow larger than its
	// clumps, so none shimmers.
	{
		float away=smoothstep(60.0,140.0,view_distance);
		float amount=far_mottle*low_camera*away;
		if(amount>0.001) {
			float footprint=max(length(wdx),length(wdy));
			float coarse=noise(world.xz*0.55+vec2(2.1,7.7));
			float fine=noise(world.xz*1.6+vec2(9.2,1.3));
			float fine_seen=1.0-smoothstep(0.2,0.45,footprint);
			float coarse_seen=1.0-smoothstep(0.6,1.4,footprint);
			float tussock=mix(0.5,coarse,coarse_seen)*0.55+mix(0.5,fine,fine_seen)*0.45;
			// Troughs darker and a little bluer-green in their shade; crowns a touch lighter.
			vec3 shade=mix(vec3(0.62,0.7,0.66),vec3(1.06,1.05,1.0),smoothstep(0.2,0.8,tussock));
			vegetation*=mix(vec3(1.0),shade,amount);
		}
	}
#if CURRENT_RENDERER != RENDERER_COMPATIBILITY
	// Wild flowers where the tufts end: a fleck of colour in each 11 cm cell that holds a
	// flower, as many as the share of tufts in flower; where pixels grow larger than the
	// flecks they average into a tint.
	// Only drifts show from afar (single sprigs among the grass are lost at that range).
	// Up to where pixels outgrow them, a drift is small flecks of petal colour covering
	// about the share of the view flowers cover among the tufts (a few percent); beyond,
	// the flecks average into the same coverage of petal colour over the grass.
	vec4 bloom=texture(meadow_bloom,family_uv)*in_meadow;
	float drift=smoothstep(0.12,0.4,bloom.a);
	if(drift>0.001) {
		vec2 fleck_cell=floor(world.xz*9.0);
		vec2 fleck_at=fract(world.xz*9.0)-vec2(hash(fleck_cell+vec2(7.1,0.0)),hash(fleck_cell+vec2(0.0,3.7)))*0.5-0.25;
		float fleck=step(hash(fleck_cell),bloom.a*1.1)*(1.0-smoothstep(0.14,0.2,length(fleck_at)));
		float footprint=max(length(wdx),length(wdy));
		float coverage=bloom.a*0.12;
		float flowers=mix(fleck,coverage,smoothstep(0.03,0.1,footprint))*drift;
		// As the tufts thin out with distance (grass_batch.gd), the ground's flowers take over.
		float thinned=1.0-pow(1.0-clamp((view_distance-tuft_vanish.x)/(tuft_vanish.y-tuft_vanish.x),0.0,1.0),3.0);
		vegetation=mix(vegetation,bloom.rgb*meadow_tint,flowers*thinned);
	}
#endif
	float bank_soil=river*smoothstep(0.20+bank_shift,0.42+bank_shift,shore);
	// Water here (surface, depth, current): the surface lies far below the ground away
	// from water, so no bed or splash.
	vec2 valley_uv=(world.xz-field_rect.xy)/field_rect.zw;
	bool in_field=field_bound && all(greaterThanEqual(valley_uv,vec2(0.0))) && all(lessThan(valley_uv,vec2(1.0)));
	vec4 water=in_field?texture(field_a,valley_uv):vec4(-1000.0,0.0,0.0,0.0);
	float level=water.r;
	// Tall gorge walls show rock, dry above the splash zone; low banks stay earth.
	float above=world.y-level;
	float cliff=smoothstep(0.6,1.3,above)*smoothstep(0.2,0.5,1.0-abs(normalize(terrain_normal).y));
	bank_soil*=1.0-cliff;
	vec3 sediment=soil.rgb*mix(vec3(1.0),vec3(0.46,0.38,0.30),bank_soil);
	// Taller cut banks dry out above the splash zone into paler, layered loam.
	sediment=mix(sediment,soil.rgb*vec3(0.92,0.78,0.60),smoothstep(0.5,1.3,above)*bank_soil*0.7);
	// Subtle horizontal sediment layers on the steeper bank faces.
	sediment*=1.0-bank_soil*0.10*(0.5+0.5*sin(world.y*42.0+macro*4.0));
	vec3 color=mix(vegetation,sediment,blend);
	vec4 detail=mix(gs,ss,blend);
	// The backswamp's floor (vertex colour blue): sodden peat between tussocks of
	// yellowing sedge.
	float marsh=COLOR.b;
	// Rotated and warped, so the tussocks never line up with the noise lattice.
	vec2 tq=mat2(vec2(0.8,0.6),vec2(-0.6,0.8))*world.xz*0.9+vec2(macro*3.0,1.7);
	float tussock=smoothstep(0.3,0.7,noise(tq+vec2(noise(tq*1.9)*1.2,0.0))*0.7+noise(tq*2.3+vec2(4.1,2.2))*0.3);
	if(marsh>0.01) {
		vec3 peat=soil.rgb*vec3(0.40,0.35,0.29);
		vec3 sedge=vegetation*vec3(1.08,0.98,0.60);
		color=mix(color,mix(peat,sedge,tussock),marsh*0.85);
		detail=mix(detail,mix(ss,gs,tussock),marsh*0.7);
	}
	detail=mix(detail,vec4(0.5,0.5,0.92,0.96),meadow_lod*(1.0-blend));
	float inland=(1.0-gravel)*(1.0-bank_soil)*ground_detail_amount;
	float ragged=(patch-0.5)*0.16*(1.0-meadow_lod);
	// A few restrained bare patches in the pristine meadow; worn paths are the real dirt.
	float dirt_patch=smoothstep(0.08,0.78,mosaic.r+ragged)*inland*mix(0.2,0.06,meadow_lod);
	// Trodden paths (vertex colour green): the coves' ways down to the western river.
	dirt_patch=max(dirt_patch,COLOR.g*(0.75+0.25*patch));
	// Paths settlers wear by walking (wear read at about a metre's blur, which keeps them
	// off the tile grid). Light wear is trampled grass, flattened and yellowed; a much-used
	// way is a narrow tread of bare earth with a crisp, ragged edge, lighter where most
	// compacted and darker along its lip.
	float trodden=0.0;
	float trampled=0.0;
	float tread_core=0.0;
#if CURRENT_RENDERER != RENDERER_COMPATIBILITY
	vec2 wear_uv=(world.xz-vec2(-260.0,-150.0))/vec2(510.0,670.0);
	float wear=mix(textureLod(ground_wear,wear_uv,0.0).r,textureLod(ground_wear,wear_uv,1.4).r,0.6);
	float edge_noise=noise(world.xz*6.0)-0.5+(noise(world.xz*17.0)-0.5)*0.4;
	// A fine grain frays the edge over a hand's breadth, where pixels are small enough.
	float grain=(noise(world.xz*28.0)-0.5)*0.1*(1.0-smoothstep(0.012,0.03,max(length(wdx),length(wdy))));
	trodden=smoothstep(0.38,0.46,wear+edge_noise*0.22+grain);
	trampled=smoothstep(0.12,0.3,wear)*(1.0-trodden);
	tread_core=smoothstep(0.5,0.75,wear);
	vegetation*=mix(vec3(1.0),vec3(1.12,1.05,0.78),trampled);
	color=mix(color,vegetation,(1.0-blend)*trampled);
	dirt_patch=max(dirt_patch,trodden);
#endif
	float gravel_patch=smoothstep(0.14,0.84,mosaic.g+ragged)*inland*mix(0.15,0.05,meadow_lod)*(1.0-trodden);
	if (earthen_rampart) {
		float shoulder = 1.0 - abs(normalize(terrain_normal).y);
		dirt_patch = max(dirt_patch, smoothstep(0.08, 0.47, shoulder + (patch - 0.5) * 0.16) * 0.55);
	}
	if(dirt_patch>0.001) {
		vec4 dirt=texture(dirt_color,uv*0.91);
		vec4 ds=texture(dirt_surface,uv*0.91);
		// Trodden earth: a muted warm brown (half the clay's colour, its mottling halved),
		// lighter where compacted, darker at the lip.
		vec3 earth=mix(vec3(0.118,0.098,0.074),dirt.rgb,0.5);
		earth=mix(vec3(dot(earth,vec3(0.2126,0.7152,0.0722))),earth,0.6)*vec3(0.88,0.78,0.66)*1.25;
		earth*=mix(0.85,1.0,smoothstep(0.0,0.6,tread_core+0.4*trodden))*mix(1.0,1.1,tread_core);
		color=mix(color,mix(dirt.rgb*vec3(0.74,0.70,0.63),earth,trodden),dirt_patch);
		detail=mix(detail,mix(ds,vec4(ds.rg,0.9,ds.a),trodden),dirt_patch);
	}
	color=mix(color,soil.rgb*vec3(0.62,0.64,0.61),gravel_patch);
	detail=mix(detail,ss,gravel_patch);
	float slope=1.0-abs(normalize(terrain_normal).y);
	// On the hills beyond the map, turf holds slopes a hill pasture holds (rock from about
	// 37 degrees, bare by 57); in the valley, rock shows from 25 degrees, as on the gorge
	// walls and cut banks. (meadow.gdshader's outside_map, the same shape.)
	vec2 main_d=abs(world.xz-vec2(125.0,25.0))-vec2(125.0,175.0);
	vec2 annex_d=abs(world.xz-vec2(-130.0,310.0))-vec2(130.0,210.0);
	float outside=min(length(max(main_d,vec2(0.0)))+min(max(main_d.x,main_d.y),0.0),length(max(annex_d,vec2(0.0)))+min(max(annex_d.x,annex_d.y),0.0));
	float hills=smoothstep(0.0,20.0,outside);
	float rock=max(smoothstep(mix(0.09,0.2,hills),mix(0.38,0.45,hills),slope),meadow_high_rock(world.y,patch));
	rock=max(rock,smoothstep(0.18,0.85,mosaic.b+ragged)*inland*mix(0.12,0.04,meadow_lod)*(1.0-trodden));
	rock*=1.0-bank_soil; // Cut river banks expose earth, not grey cliff rock.
	rock*=1.0-smoothstep(0.0,0.3,marsh); // The swamp's pools have soft peat banks.
	if(!earthen_rampart && rock>0.01) {
		vec3 weights=pow(abs(terrain_normal),vec3(4.0)); weights/=max(dot(weights,vec3(1)),0.001);
		vec3 stone=texture(rock_color,world.zy*0.22).rgb*weights.x+texture(rock_color,world.xz*0.22).rgb*weights.y+texture(rock_color,world.xy*0.22).rgb*weights.z;
		float face=smoothstep(0.35,0.7,slope);
		// Steep faces are bedded rock: courses 0.25-0.8 m thick between dark bedding
		// planes, split into blocks by vertical joints, each block its own tone, dark
		// streaks where water runs down, lichen and moss on the ledges. The texture keeps
		// only its grain there (it read as a pale mottle).
		// Courses meander and swell (bedding is never ruled), each weathered back under the
		// one above so its top lies in shadow; joints are sparse, wander, and cross only
		// some courses.
		vec2 along=vec2(world.x+world.z,world.x-world.z)*0.7071;
		float course_y=world.y*1.5+noise(vec2(along.x*0.045,world.y*0.2))*2.2+noise(vec2(along.x*0.35,world.y*0.9))*0.35;
		float course=floor(course_y);
		float in_course=fract(course_y);
		float bedding=(1.0-smoothstep(0.0,0.05,in_course))*mix(0.4,1.0,noise(vec2(along.x*0.6,course)));
		float undercut=mix(0.62,1.0,smoothstep(0.55,1.0,1.0-in_course));
		float joint_x=along.x*(0.28+0.22*hash(vec2(course,3.0)))+hash(vec2(course,7.0))*5.0;
		float in_block=fract(joint_x+(noise(vec2(world.y*2.0,along.x*0.4))-0.5)*0.35);
		float joint=(1.0-smoothstep(0.0,0.03,in_block))*step(0.45,hash(vec2(course,floor(joint_x))));
		float block_tone=hash(vec2(course,floor(joint_x)));
		vec3 bedrock=mix(vec3(0.13,0.125,0.11),vec3(0.2,0.18,0.15),block_tone)*mix(0.85,1.15,dot(stone,vec3(0.333))/0.42)*mix(0.9,1.1,noise(vec2(along.x*0.3,course)));
		float streak=smoothstep(0.55,0.8,noise(vec2(along.x*2.2,world.y*0.25)))*0.35;
		bedrock*=(1.0-streak)*undercut*mix(1.0,0.4,max(bedding,joint));
		float ledge=smoothstep(0.55,0.9,1.0-slope)*face;
		bedrock=mix(bedrock,vec3(0.07,0.11,0.035),ledge*smoothstep(0.4,0.7,noise(world.xz*1.7))*0.8);
		// Lichen in small crusts on the face (drawn on the face's own plane, not smeared
		// along it).
		bedrock=mix(bedrock,vec3(0.3,0.32,0.25),(1.0-ledge)*smoothstep(0.66,0.74,noise(vec2(along.x,world.y)*5.0))*0.35);
		stone*=mix(1.0,mix(0.78,1.22,noise(vec2(world.y*2.6,along.x*0.05))),face);
		vec3 rock_colour=mix(stone*(0.66+macro*0.25),bedrock,face);
		color=mix(color,rock_colour,rock);
		detail=mix(detail,texture(rock_surface,world.xz*0.22),rock);
		detail.b=mix(detail.b,0.94,rock*face);
	}
	float bed=smoothstep(level-0.01,level-0.30,world.y);
	// Gravel spills onto the exposed bank in patches.
	float bank_gravel=bank_soil*smoothstep(0.50,0.80,noise(world.xz*0.21+vec2(macro*2.3,4.1)))*(1.0-bed);
	if(bank_gravel>0.001) {
		vec2 buv=world.xz/1.25;
		// River stones are mostly greys and browns: the texture's colours are softened.
		// On steep banks the gravel lies on the face, not smeared down it.
		vec2 face_uv=vec2((world.x+world.z)*0.7071,world.y)/1.25;
		vec3 gravel_colour=mix(texture(riverbed_color,buv).rgb,texture(riverbed_color,face_uv).rgb,smoothstep(0.35,0.6,slope));
		gravel_colour=mix(vec3(dot(gravel_colour,vec3(0.2126,0.7152,0.0722))),gravel_colour,0.55)*vec3(0.98,0.95,0.9);
		color=mix(color,gravel_colour,bank_gravel);
		detail=mix(detail,texture(riverbed_surface,buv),bank_gravel);
	}
	float wet=smoothstep(0.28,0.58,shore)*(1.0-smoothstep(0.35,1.1,above));
	// Standing water glistens on the peat between the tussocks.
	wet=max(wet,marsh*(1.0-tussock)*0.8);
	// Ground the water covered recently stays dark and glossy while it dries (the water
	// field's wet memory, from a simulation's falling levels or floods).
#if CURRENT_RENDERER != RENDERER_COMPATIBILITY
	float memory=in_field?texture(field_b,valley_uv).a:0.0;
	wet=max(wet,memory*(1.0-smoothstep(0.3,2.5,above)));
#endif
	// Rain darkens and glosses the ground while it lasts and as it dries (weather.gd).
	wet=max(wet,rain_wetness*0.7);
	// Splash line: the few centimetres of bank above the water stay darker and glossier.
	float splash=(1.0-smoothstep(level,level+0.10+0.03*patch,world.y))*(1.0-bed)*river;
	ALBEDO=color*mix(1.0,0.53,wet)*mix(1.0,0.78,splash);
	// Submerged bed below the water surface. Only High water shows it; Standard's
	// opaque water covers it, so Standard skips this work.
	if(bed>0.001 && riverbed_detail) {
		// The bed follows the current: fast water keeps bare rock and cobbles clean,
		// moderate water sorts gravel into patches and streaks, slow water drops sand,
		// and deep, still pools fill with silt. Stones come at three sizes, their mix
		// and colour changing every few metres, with no visible repeat up close.
		float below=level-world.y;
		float speed=length(water.ba);
		vec2 flow=speed>0.02?water.ba/speed:vec2(0.0,1.0);
		// Position across and along the current, for streaks and ripples.
		vec2 stream=vec2(dot(world.xz,vec2(flow.y,-flow.x)),dot(world.xz,flow));
		float streak=noise(vec2(stream.x*1.1,stream.y*0.18));
		float zone=noise(world.xz*0.19+vec2(macro*2.1,patch));
		float sorting=smoothstep(0.3,0.7,zone*0.6+streak*0.4);
		float cobbles=smoothstep(0.45,1.1,speed)*smoothstep(0.35,0.7,macro+patch*0.3-0.15);
		mat2 turn=mat2(vec2(0.0,1.0),vec2(-1.0,0.0))/0.62;
		vec2 fine_uv=turn*world.xz+vec2(0.37,0.11);
		vec2 coarse_uv=world.xz/1.25;
		// Up close the stones are sampled without their repeat; far off, mipmaps blur
		// the repeat away and one plain lookup per size does.
		float near_bed=1.0-smoothstep(35.0,70.0,distance(CAMERA_POSITION_WORLD,world));
		vec3 pebbles=vec3(0.0);
		vec4 pebble_surface=vec4(0.0);
		if(sorting<0.99) {
			pebbles+=(near_bed>0.01?untiled(riverbed_color,fine_uv,patch,turn*wdx,turn*wdy):textureGrad(riverbed_color,fine_uv,turn*wdx,turn*wdy)).rgb*(1.0-sorting);
			pebble_surface+=textureGrad(riverbed_surface,fine_uv+sin(vec2(3.0,7.0)*floor(patch*8.0)),turn*wdx,turn*wdy)*(1.0-sorting);
		}
		if(sorting>0.01) {
			pebbles+=(near_bed>0.01?untiled(riverbed_color,coarse_uv,zone,wdx/1.25,wdy/1.25):textureGrad(riverbed_color,coarse_uv,wdx/1.25,wdy/1.25)).rgb*sorting;
			pebble_surface+=textureGrad(riverbed_surface,coarse_uv+sin(vec2(3.0,7.0)*floor(zone*8.0)),wdx/1.25,wdy/1.25)*sorting;
		}
		if(cobbles>0.01) {
			mat2 large=mat2(vec2(0.62,0.62),vec2(-0.62,0.62))/2.1;
			vec2 big_uv=large*world.xz+vec2(0.71,0.29);
			pebbles=mix(pebbles,textureGrad(riverbed_color,big_uv,large*wdx,large*wdy).rgb*0.92,cobbles);
			pebble_surface=mix(pebble_surface,textureGrad(riverbed_surface,big_uv,large*wdx,large*wdy),cobbles);
		}
		// Stone colour drifts between warm brown, grey and near-black basalt patches;
		// the current scrubs shallow bars clean and pale, slower water stains stones dark.
		pebbles*=mix(vec3(1.10,0.99,0.84),vec3(0.82,0.88,0.96),smoothstep(0.2,0.8,macro));
		pebbles*=1.0-0.5*smoothstep(0.6,0.84,patch*0.7+zone*0.3);
		pebbles*=1.0+0.22*smoothstep(0.7,0.2,below)*smoothstep(0.3,0.8,speed);
		// Bare bedrock where the current scours hardest: flat slabs split by joints.
		float slab=smoothstep(1.2,2.4,speed)*smoothstep(0.3,0.6,zone);
		vec3 bedrock=vec3(0.0);
		vec4 bedrock_detail=vec4(0.5,0.5,0.9,0.9);
		if(slab>0.01) {
			bedrock=textureGrad(rock_color,world.xz*0.16,wdx*0.16,wdy*0.16).rgb*vec3(0.78,0.80,0.82);
			bedrock*=1.0-0.55*(1.0-smoothstep(0.0,0.045,abs(noise(world.xz*0.85+vec2(1.3,7.1))-0.5)));
			bedrock_detail=textureGrad(rock_surface,world.xz*0.16,wdx*0.16,wdy*0.16);
		}
		// Sand where the current slackens, rippled across it and settling behind stones;
		// still water (the pond, the swamp's pools) collects silt and dark organic mud.
		float slack=1.0-smoothstep(0.2,0.55,speed);
		float still=1.0-smoothstep(0.1,0.22,speed);
		float sand=clamp(slack*(1.0-still)*smoothstep(0.35,0.65,1.0-zone)*1.2+smoothstep(0.62,0.85,streak)*0.45*(1.0-slab)*(1.0-still),0.0,1.0);
		vec3 sand_color=soil.rgb*vec3(1.18,1.06,0.84)*(0.93+0.07*sin(stream.y*7.0+patch*3.0));
		float silt=clamp(smoothstep(0.62,0.86,patch)*0.7*slack+smoothstep(1.0,2.2,below)*0.75*(1.0-smoothstep(0.5,1.2,speed))+marsh*0.8,0.0,1.0);
		vec3 bed_color=mix(pebbles,bedrock,slab);
		bed_color=mix(bed_color,sand_color,sand*(1.0-slab)*0.85);
		bed_color=mix(bed_color,soil.rgb*vec3(0.56,0.50,0.42),silt*0.85);
		bed_color=mix(bed_color,bed_color*vec3(0.62,0.80,0.50),smoothstep(0.45,0.85,patch)*0.45*smoothstep(0.3,0.9,below)*(1.0-slab));
		// The swamp's pools lie on soft, dark organic mud.
		bed_color=mix(bed_color,soil.rgb*vec3(0.30,0.27,0.21)*(0.85+0.3*patch),marsh);
		ALBEDO=mix(ALBEDO,bed_color*0.80,bed);
		vec4 bed_detail=mix(pebble_surface,bedrock_detail,slab);
		bed_detail=mix(bed_detail,vec4(0.5,0.5,0.9,0.9),max(max(silt*0.85,sand*0.6),marsh));
		detail=mix(detail,bed_detail,bed);
	}
	// Linear-luminance-preserving desaturation; shared by all ground LODs.
	ALBEDO=mix(vec3(dot(ALBEDO,vec3(0.2126,0.7152,0.0722))),ALBEDO,look_saturation);
	ROUGHNESS=mix(detail.b,0.36,wet);
	AO=detail.a*canopy_sky(world.xz);
	SPECULAR=mix(0.25,0.55,wet);
	sun_specular=SPECULAR;
	// Mipmaps preserve mean colour; fade relief before subpixel sparkle.
	float relief=1.0-smoothstep(40.0,135.0,distance(CAMERA_POSITION_WORLD,world));
	vec2 gradient=(detail.rg*2.0-1.0)*relief*0.65;
	vec3 n=normalize(terrain_normal+vec3(gradient.x,0,gradient.y));
	NORMAL=normalize((VIEW_MATRIX*vec4(n,0)).xyz);
}
