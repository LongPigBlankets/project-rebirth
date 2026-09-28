shader_type spatial;
render_mode cull_disabled;
uniform vec4 contents_color : source_color = vec4(.35,.72,.86,1.0);
uniform sampler2D weave : source_color, filter_linear_mipmap, repeat_enable;
void fragment() {
    ALBEDO = contents_color.rgb * texture(weave, UV).rgb;
    ROUGHNESS = .98;
    METALLIC = 0.0;
}
