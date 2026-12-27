#ifndef SURVEY_FRAME
#define SURVEY_FRAME
// Northwest corner of the terrain field, matching WorldExtent.CORNER.
const vec2 FIELD=vec2(-2280.,-17680.);
const vec2 FIELD_END=FIELD+vec2(10000.,22600.);
// Metres past the west, east or south border, negative inside. The north is open sea.
float past_border(vec2 p) {
	return max(max(FIELD.x-p.x,p.x-FIELD_END.x),p.y-FIELD_END.y);
}
// The coast goes on past the borders with bays and headlands of its own:
// metres it lies further south. WorldExtent.coast_shift matches this.
float coast_shift(float x) {
	float d=max(FIELD.x-x,x-FIELD_END.x);
	if(d<=0.) return 0.;
	return smoothstep(0.,350.,d)*(95.*sin(d*.0043)+48.*sin(d*.0117+1.3)+17.*sin(d*.0310+.4));
}
// Past a border, look up the land up to 200 m inside it, so the last sample
// is not drawn out into stripes. WorldExtent.folded matches this.
vec2 folded(vec2 p) {
	if(past_border(p)<=0.) return p;
	p.y-=coast_shift(p.x)*(1.-smoothstep(2000.,3000.,p.y-FIELD.y));
	vec2 edge=vec2(clamp(p.x,FIELD.x,FIELD_END.x),min(p.y,FIELD_END.y));
	return edge-clamp(p-edge,vec2(-200.),vec2(200.));
}
#endif
