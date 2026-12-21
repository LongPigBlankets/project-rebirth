// Same geography in metres as world_extent.gd and native/src/outskirts.rs.
float shoreline(float z) {
	return -4500.0 + dot(vec3(90.0,35.0,15.0),sin(TAU*z/vec3(4800.0,1650.0,460.0)));
}

float grid_span(float q) {
	// Concentrate vertices around the lens. Far terrain reaches the clip plane.
	float q2=q*q;
	return q*(156.0+q2*q2*3300.0);
}

float shore_wash(vec2 p, vec4 primary) {
	return sin(dot(p,primary.xy)+primary.z+0.44*sin(0.29*p.y));
}
