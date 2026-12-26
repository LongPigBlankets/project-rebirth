// Tile-centred flow samples and the extra row and column of bank corners
// must always use the same world extent, including the northern extension.
uniform vec4 field_rect;
uniform float river_seconds=-1.;
vec2 shore_uv(vec2 p) { return ((p-field_rect.xy)*.5+.5)/(field_rect.zw*.5+1.); }
vec2 field_uv(vec2 p) { return (p-field_rect.xy)/field_rect.zw; }
