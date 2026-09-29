// The meadow's variation over the land, shared by the ground (ground.gdshader) and the
// tufts over it (meadow.gdshader), so the two agree where the tufts sink into the ground.
float hash(vec2 p) { vec3 a=fract(vec3(p.xyx)*0.1031); a+=dot(a,a.yzx+33.33); return fract((a.x+a.y)*a.z); }
float noise(vec2 p) {
	vec2 i=floor(p),f=fract(p); f=f*f*(3.0-2.0*f);
	return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);
}
// Moisture at two scales (features of about 20 m and 6 m).
float meadow_macro(vec2 xz) {
	return noise(xz*0.047)*0.65+noise(xz*0.16)*0.35;
}
// Clumps of a few metres, warped by the moisture.
float meadow_patch(vec2 xz,float macro) {
	return noise(xz*0.37+vec2(macro*3.0));
}
// Colour multiplier of the grass at a point: broad swaths (about 50 m) of lusher, darker
// green in the hollows and drier, paler grass on the rises, moisture on top, and the
// clumps. It is what gives the meadow its patchwork from far above.
vec3 meadow_variation(vec2 xz,float macro,float patch) {
	float swath=noise(xz*0.019+vec2(11.3,4.7))*0.6+macro*0.4;
	vec3 wide=mix(vec3(0.84,0.93,0.80),vec3(1.09,1.05,0.92),smoothstep(0.2,0.8,swath));
	vec3 moist=mix(vec3(0.93,0.97,0.9),vec3(1.04,1.02,0.99),macro);
	// Clumps a metre or so across, some greener, some yellower.
	float clump=noise(xz*0.9+vec2(5.3,1.7));
	vec3 clumps=mix(vec3(0.95,0.99,0.93),vec3(1.05,1.01,0.94),clump);
	return wide*moist*clumps*(0.91+patch*0.16);
}
// Bare rock breaking the turf high on the hills (ground.gdshader's height-driven rock):
// the odd rocky patch toward the crests. (It once took half of every hill above 20 m, and
// from the meadow the hills read as bald.)
float meadow_high_rock(float height,float patch) {
	return smoothstep(14.0,30.0,height)*smoothstep(0.62,0.85,patch);
}
