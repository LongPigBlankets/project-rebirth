shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_back, shadows_disabled;
void fragment() {
    ALBEDO = vec3(.48, .50, .52);
    ALPHA = .08 * pow(1.0 - abs(dot(normalize(NORMAL), normalize(VIEW))), 1.4);
}
