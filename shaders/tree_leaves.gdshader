shader_type spatial;
// Leaf cards of the valley's trees (tree_library.gd): each card shows a spray from the
// leaf atlas (tools/bake_leaves.gd). COLOR.rgb tints the card (its cluster's shade) and
// COLOR.a is how far out in the crown it sits (inner cards are shaded). The vertex
// normal leans out from the crown's centre, so a crown shades as one soft mass; CUSTOM0
// is the card's own face and TANGENT its right-hand edge, so the atlas normal can tilt
// each leaf; CUSTOM0.w is the species plus the cluster's random number. UV2.x is the
// card's sway phase and UV2.y its height as a share of the tree's.
render_mode cull_disabled;
uniform sampler2D leaf_color : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
// Normal x and z, each leaf's own random number (0 on twigs), coverage.
uniform sampler2D leaf_normal : filter_linear_mipmap_anisotropic, repeat_disable;
// Fixed sway time for review captures; negative follows the engine clock.
uniform float motion_time = -1.0;
uniform vec3 leaf_tint = vec3(1.0);
// Broadleaves' greens a little deeper and less lime than the atlas (conifers keep theirs):
// from above a real wood is darker than the meadow round it, not a brighter yellow-green.
uniform vec3 broadleaf_tint = vec3(0.84,0.8,0.98);
// How much light passes through a leaf: a sunlit leaf seen from beneath glows a clear
// yellow-green. Transmission filters through the leaf twice over (albedo squared, scaled
// back up), so it stays saturated under the tone curve's highlight shoulder instead of
// going white. Needles pass far less than broad leaves.
uniform float translucency = 0.45;
// How much of the crown's inner shade (card_info.a) dims the sun as well as the sky: the
// inner leaves of a real crown lie in the outer ones' shadow, finer than the shadow map.
uniform float inner_shade = 0.65;
// Near the camera, cards and limbs fade out (a view from inside a crown is a smear);
// conifer fronds, broad and flat, fade from further out.
uniform vec2 near_fade = vec2(1.5,3.0);
uniform vec2 near_fade_needles = vec2(3.0,5.0);
// Seasons (tree_library.gd set_season): autumn turns the broadleaves' leaves from green
// through yellow and russet (red for maple) to brown, each tree, cluster and leaf at its
// own moment; leaf_fall then drops them one by one until the trees stand bare. Conifers
// keep their needles.
uniform float autumn : hint_range(0.0,1.0) = 0.0;
uniform float leaf_fall : hint_range(0.0,1.0) = 0.0;
// Each card turns about its own spine toward the camera, by at most this angle (radians),
// so no card is seen near edge-on; less as the camera looks along the spine. CUSTOM1 is
// the vertex's place off the spine: across it (along TANGENT) and below it (along -face).
uniform float turn_to_view = 1.05;
varying vec3 crown_normal;
varying vec3 card_face;
varying vec3 card_right;
varying vec3 card_down;
varying vec4 card_info;
varying float needles;
varying float species;
varying float cluster;
varying float tree_random;
// Each tree's own shade of its species' green.
varying vec3 tree_tint;
// Default lighting, with the clouds' shadows on the sun, and leaves glowing when backlit
// (sunlight.gdshaderinc).
#define SUNLIGHT_FORWARD 2.0
#include "res://shaders/sunlight.gdshaderinc"

// Autumn colours (linear albedo): a first and a second hue each species turns to.
vec3 autumn_early(float kind) {
	if(kind<0.5) return vec3(0.30,0.25,0.035); // oak: dull gold
	if(kind<1.5) return vec3(0.56,0.11,0.02); // maple: orange-red
	if(kind<2.5) return vec3(0.62,0.45,0.05); // birch: golden yellow
	if(kind<3.5) return vec3(0.52,0.42,0.07); // elm: yellow
	return vec3(0.58,0.47,0.06); // poplar: yellow
}
vec3 autumn_late(float kind) {
	if(kind<0.5) return vec3(0.26,0.11,0.03); // oak: russet
	if(kind<1.5) return vec3(0.40,0.022,0.02); // maple: red
	if(kind<2.5) return vec3(0.55,0.33,0.04); // birch: deeper gold
	if(kind<3.5) return vec3(0.40,0.27,0.05); // elm: ochre
	return vec3(0.50,0.35,0.05); // poplar: amber
}

void vertex() {
	vec3 face=CUSTOM0.xyz;
	vec3 right=TANGENT;
	// Broadleaves only: conifer fronds are flat shelves, and their tiers are the point.
	if(turn_to_view>0.0 && CUSTOM0.w<4.5) {
		vec3 spine_dir=normalize(cross(face,right));
		vec3 spine=VERTEX-right*CUSTOM1.x+face*CUSTOM1.y;
		vec3 eye=(inverse(MODEL_MATRIX)*vec4(CAMERA_POSITION_WORLD,1.0)).xyz-spine;
		vec3 across_eye=eye-spine_dir*dot(eye,spine_dir);
		float off_axis=length(across_eye)/max(length(eye),1e-4);
		if(off_axis>1e-3) {
			// Turn the face, or its back if that is nearer, toward the eye.
			vec3 target=normalize(across_eye)*(dot(across_eye,face)<0.0 ? -1.0 : 1.0);
			float angle=atan(dot(cross(face,target),spine_dir),dot(face,target));
			angle=clamp(angle,-turn_to_view,turn_to_view)*smoothstep(0.2,0.5,off_axis);
			vec3 turned=face*cos(angle)+cross(spine_dir,face)*sin(angle);
			right=right*cos(angle)+cross(spine_dir,right)*sin(angle);
			NORMAL=normalize(NORMAL+(turned-face)*0.3);
			face=turned;
			VERTEX=spine+right*CUSTOM1.x-face*CUSTOM1.y;
		}
	}
	float clock=motion_time<0.0 ? TIME : motion_time;
	vec3 origin=MODEL_MATRIX[3].xyz;
	float h=UV2.y;
	float phase=UV2.x*6.2832;
	// The crown leans with the gusts; each card flutters on its own.
	vec2 prevailing=normalize(vec2(0.88,0.47));
	float gust=0.5+0.5*sin(clock*0.9-dot(origin.xz,prevailing)*0.08);
	vec3 sway=vec3(prevailing.x,0.0,prevailing.y)*(0.03+0.08*gust)*h*h;
	sway+=vec3(sin(clock*2.1+phase),sin(clock*2.7+phase*1.3)*0.5,cos(clock*1.9+phase))*0.02*h;
	mat3 model=mat3(MODEL_MATRIX);
	VERTEX+=transpose(model)*sway/dot(model[0],model[0]);
	crown_normal=(MODELVIEW_MATRIX*vec4(NORMAL,0.0)).xyz;
	card_face=(MODELVIEW_MATRIX*vec4(face,0.0)).xyz;
	card_right=(MODELVIEW_MATRIX*vec4(right,0.0)).xyz;
	card_down=(MODELVIEW_MATRIX*vec4(cross(right,face),0.0)).xyz;
	card_info=COLOR;
	species=floor(CUSTOM0.w+0.001);
	cluster=fract(CUSTOM0.w);
	needles=step(4.5,species);
	float which=fract(sin(dot(origin.xz,vec2(12.9898,78.233)))*43758.5453);
	tree_random=fract(which*13.7+0.31);
	// Broadleaves vary tree to tree a little more (yellower or bluer green, lighter or
	// darker) than conifers, which stay close to their dark green.
	vec3 hue=mix(vec3(0.93,0.97,1.06),vec3(1.07,1.03,0.9),which);
	vec3 broad_hue=mix(vec3(0.92,0.97,1.07),vec3(1.08,1.03,0.87),which);
	tree_tint=mix(broad_hue*mix(0.87,1.1,fract(which*7.13)),hue*mix(0.9,1.08,fract(which*7.13)),needles);
	sun_clouds=cloud_transmittance((MODEL_MATRIX*vec4(VERTEX,1.0)).xyz);
}

void fragment() {
	vec4 leaf=texture(leaf_color,UV);
	vec3 tilt=texture(leaf_normal,UV).rgb;
	// Keep a crown's coverage as the atlas shrinks into its mipmaps (averaging alpha would
	// thin far crowns to nothing).
	vec2 texel=UV*vec2(textureSize(leaf_color,0));
	float lod=0.5*log2(max(max(dot(dFdx(texel),dFdx(texel)),dot(dFdy(texel),dFdy(texel))),1e-6));
	// Cards seen edge-on would read as dark lines: they fade out.
	float square=abs(dot(normalize(card_face),VIEW));
	// Near the camera a dither thins the cards out rather than a hard cut: a pixel stays
	// while its noise is above the share to fade.
	vec2 fade_band=mix(near_fade,near_fade_needles,needles);
	float near=smoothstep(fade_band.x,fade_band.y,-VERTEX.z);
	float dither=fract(52.9829189*fract(dot(FRAGCOORD.xy,vec2(0.06711056,0.00583715))));
	// Each leaf's own random number, and whether this is a leaf at all (twigs are 0).
	float leaf_id=tilt.b;
	float is_leaf=smoothstep(0.03,0.09,leaf_id)*(1.0-needles);
	// Leaf fall: each leaf drops at its own moment (tree and cluster move it a little).
	float drop=0.05+0.9*clamp(mix(leaf_id,tree_random,0.3)+(cluster-0.5)*0.12,0.0,1.0);
	float falling=leaf_fall>0.0 ? is_leaf*step(drop,leaf_fall) : 0.0;
	ALPHA=leaf.a*(1.0+max(lod,0.0)*0.28)*smoothstep(0.15,0.35,square)*step(1.0-near,dither)*(1.0-falling);
	ALPHA_SCISSOR_THRESHOLD=0.5;
	vec3 face=normalize(card_face);
	vec2 nxz=tilt.rg*2.0-1.0;
	float ny=sqrt(max(1.0-dot(nxz,nxz),0.0));
	vec3 n=normalize(normalize(card_right)*nxz.x+normalize(card_down)*nxz.y+face*max(ny,0.05));
	// Seen from beneath, a leaf's tilt mirrors through the card.
	if(!FRONT_FACING) n-=2.0*dot(n,face)*face;
	NORMAL=normalize(mix(n,normalize(crown_normal),0.6));
	// A touch warmer than the atlas, the inner leaves warmer still: under a blue sky the
	// shaded side of a crown otherwise drifts teal against the olive grass.
	vec3 green=leaf.rgb*card_info.rgb*tree_tint*leaf_tint*mix(broadleaf_tint,vec3(1.0),needles)*vec3(1.06,1.0,0.82)*mix(vec3(1.1,1.0,0.8),vec3(1.0),card_info.a);
	vec3 albedo=green;
	if(autumn>0.0) {
		// Each leaf turns at its own moment, some trees and clusters earlier than others,
		// to one of its species' two autumn hues, then browns as the season ends. The
		// leaf's light and shade from the atlas carry over.
		float turn_at=0.1+0.6*clamp(mix(leaf_id,tree_random,0.4)+(cluster-0.5)*0.25,0.0,1.0);
		float turned=smoothstep(turn_at,turn_at+0.15,autumn)*is_leaf;
		float detail=clamp(dot(leaf.rgb,vec3(0.2126,0.7152,0.0722))/0.1,0.55,1.5);
		vec3 hue=mix(autumn_early(species),autumn_late(species),fract(leaf_id*7.31+cluster*0.5))*detail*mix(0.85,1.1,tree_random);
		hue=mix(hue,vec3(0.16,0.09,0.04)*detail,smoothstep(0.85,1.0,autumn)*0.7);
		albedo=mix(green,hue,turned);
	}
	// Wet leaves are a little darker and glossier (weather.gd).
	ALBEDO=albedo*mix(1.0,0.88,rain_wetness);
	// A waxy sheen on the upper faces only (from below, a leaf glows but does not shine),
	// little at a graze, and duller on needles: a card's normals are smoother than its
	// leaves, so a strong sheen would whiten whole sprays at once.
	ROUGHNESS=mix(0.55,0.75,needles);
	SPECULAR=FRONT_FACING ? mix(0.04,0.22,smoothstep(0.1,0.6,abs(dot(NORMAL,VIEW))))*mix(1.0,0.4,needles)*mix(1.0,1.6,rain_wetness) : 0.0;
	sun_specular=SPECULAR;
	// Transmitted light, its brightest channel held under 0.35 so autumn's bright
	// yellows glow gold without burning out.
	vec3 through=ALBEDO*ALBEDO*vec3(12.6,11.2,8.4);
	through/=max(1.0,max(through.r,max(through.g,through.b))/0.35);
	BACKLIGHT=through*translucency*mix(1.0,0.32,needles)*mix(0.6,1.0,card_info.a);
	// Inner leaves see less sky; the whole crown a third less than open ground.
	AO=mix(0.25,0.75,card_info.a);
	AO_LIGHT_AFFECT=inner_shade;
}
