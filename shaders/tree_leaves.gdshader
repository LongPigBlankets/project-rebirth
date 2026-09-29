shader_type spatial;
// Leaf cards of the valley's trees (tree_library.gd): each card shows a spray from the
// leaf atlas (tools/bake_leaves.gd). COLOR.rgb tints the card and COLOR.a is how far out
// in the crown it sits (inner cards are shaded). The vertex normal leans out from the
// crown's centre, so a crown shades as one soft mass; CUSTOM0 is the card's own face and
// TANGENT its right-hand edge, so the atlas normal can tilt each leaf. UV2.x is the
// card's sway phase and UV2.y its height as a share of the tree's.
render_mode cull_disabled;
uniform sampler2D leaf_color : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D leaf_normal : filter_linear_mipmap_anisotropic, repeat_disable;
// Fixed sway time for review captures; negative follows the engine clock.
uniform float motion_time = -1.0;
uniform vec3 leaf_tint = vec3(1.0);
// How much light passes through a leaf: a sunlit leaf seen from beneath glows a clear
// yellow-green. Transmission filters through the leaf twice over (albedo squared, scaled
// back up), so it stays saturated under the tone curve's highlight shoulder instead of
// going white. Needles pass far less than broad leaves.
uniform float translucency = 1.0;
// Near the camera, cards and limbs fade out (a view from inside a crown is a smear);
// conifer fronds, broad and flat, fade from further out.
uniform vec2 near_fade = vec2(1.5,3.0);
uniform vec2 near_fade_needles = vec2(3.0,5.0);
varying vec3 crown_normal;
varying vec3 card_face;
varying vec3 card_right;
varying vec3 card_down;
varying vec4 card_info;
varying float needles;
// Each tree's own shade of its species' green.
varying vec3 tree_tint;

void vertex() {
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
	card_face=(MODELVIEW_MATRIX*vec4(CUSTOM0.xyz,0.0)).xyz;
	card_right=(MODELVIEW_MATRIX*vec4(TANGENT,0.0)).xyz;
	card_down=(MODELVIEW_MATRIX*vec4(cross(TANGENT,CUSTOM0.xyz),0.0)).xyz;
	card_info=COLOR;
	// Conifer tiles are the atlas' last four: spruce on the right half of row 2, fir on
	// row 3 (tree_library.gd, tools/bake_leaves.gd).
	needles=max(step(0.75,UV.y),step(0.5,UV.y)*step(0.5,UV.x));
	float which=fract(sin(dot(origin.xz,vec2(12.9898,78.233)))*43758.5453);
	tree_tint=mix(vec3(0.93,0.97,1.06),vec3(1.07,1.03,0.9),which)*mix(0.88,1.1,fract(which*7.13));
}

void fragment() {
	vec4 leaf=texture(leaf_color,UV);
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
	ALPHA=leaf.a*(1.0+max(lod,0.0)*0.28)*smoothstep(0.15,0.35,square)*step(1.0-near,dither);
	ALPHA_SCISSOR_THRESHOLD=0.5;
	vec3 tilt=texture(leaf_normal,UV).rgb;
	vec3 face=normalize(card_face);
	vec3 n=normalize(normalize(card_right)*(tilt.r*2.0-1.0)+normalize(card_down)*(tilt.g*2.0-1.0)+face*max(tilt.b,0.05));
	// Seen from beneath, a leaf's tilt mirrors through the card.
	if(!FRONT_FACING) n-=2.0*dot(n,face)*face;
	NORMAL=normalize(mix(n,normalize(crown_normal),0.6));
	// A touch warmer than the atlas, the inner leaves warmer still: under a blue sky the
	// shaded side of a crown otherwise drifts teal against the olive grass.
	ALBEDO=leaf.rgb*card_info.rgb*tree_tint*leaf_tint*vec3(1.06,1.0,0.82)*mix(vec3(1.1,1.0,0.8),vec3(1.0),card_info.a);
	// A waxy sheen on the upper faces only (from below, a leaf glows but does not shine),
	// little at a graze, and duller on needles: a card's normals are smoother than its
	// leaves, so a strong sheen would whiten whole sprays at once.
	ROUGHNESS=mix(0.55,0.75,needles);
	SPECULAR=FRONT_FACING ? mix(0.04,0.22,smoothstep(0.1,0.6,abs(dot(NORMAL,VIEW))))*mix(1.0,0.4,needles) : 0.0;
	BACKLIGHT=ALBEDO*ALBEDO*vec3(12.6,11.2,8.4)*translucency*mix(1.0,0.32,needles)*mix(0.6,1.0,card_info.a);
	// Inner leaves see less sky; the whole crown a third less than open ground.
	AO=mix(0.25,0.75,card_info.a);
	AO_LIGHT_AFFECT=0.3;
}
