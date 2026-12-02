shader_type spatial;
render_mode unshaded, fog_disabled, depth_test_disabled, depth_draw_never, cull_disabled;
uniform sampler2D screen_texture : hint_screen_texture, repeat_disable, filter_linear_mipmap;
uniform sampler2D depth_texture : hint_depth_texture, repeat_disable, filter_nearest;
uniform sampler2D normal_roughness_texture : hint_normal_roughness_texture, repeat_disable, filter_nearest;
uniform bool post_enabled = true;
uniform float brightness = 1.0;
uniform float contrast = 1.0;
uniform float saturation = 1.0;
uniform float temperature = 0.0;
uniform float tint = 0.0;
uniform float vignette = 0.0;
uniform float film_grain = 0.0;
uniform float grain_scale = 1.5;
uniform float sharpen = 0.0;
uniform float posterize_levels = 0.0;
uniform float dither_amount = 0.0;
uniform bool bloom_enabled = true;
uniform float bloom_threshold = 1.0;
uniform float halo_intensity = 1.0;
uniform float halo_size = 1.5;
uniform float emissive_edge_darkening = 0.45;
uniform bool outline_enabled = false;
uniform vec4 outline_color : source_color = vec4(0.04, 0.07, 0.1, 1.0);
uniform float outline_width = 1.5;
uniform float outline_opacity = 0.7;
uniform float depth_threshold = 0.012;
uniform float normal_threshold = 0.34;
uniform float silhouette_strength = 1.0;
uniform float crease_strength = 0.7;
uniform float distance_fade = 0.25;

void vertex() { POSITION = vec4(VERTEX.xy, 1.0, 1.0); }
float linear_depth(vec2 uv, mat4 inv_projection) {
    float depth = texture(depth_texture, uv).r;
    vec4 view = inv_projection * vec4(uv * 2.0 - 1.0, depth, 1.0);
    return -view.z / max(0.00001, view.w);
}
float hash21(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
}
void fragment() {
    vec2 pixel = outline_width / vec2(textureSize(screen_texture, 0));
    vec3 center = texture(screen_texture, SCREEN_UV).rgb;
    vec3 north = texture(screen_texture, SCREEN_UV + vec2(0.0, pixel.y)).rgb;
    vec3 south = texture(screen_texture, SCREEN_UV - vec2(0.0, pixel.y)).rgb;
    vec3 east = texture(screen_texture, SCREEN_UV + vec2(pixel.x, 0.0)).rgb;
    vec3 west = texture(screen_texture, SCREEN_UV - vec2(pixel.x, 0.0)).rgb;
    vec3 color = center;
    if (post_enabled) color += (center * 4.0 - north - south - east - west) * sharpen;
    if (bloom_enabled && halo_intensity > 0.001) {
        vec2 halo_pixel = halo_size * 2.4 / vec2(textureSize(screen_texture, 0));
        vec2 directions[8] = vec2[8](
            vec2(1.0, 0.0), vec2(-1.0, 0.0), vec2(0.0, 1.0), vec2(0.0, -1.0),
            vec2(0.707, 0.707), vec2(-0.707, 0.707), vec2(0.707, -0.707), vec2(-0.707, -0.707));
        vec3 halo = vec3(0.0);
        float threshold = max(1.0, bloom_threshold);
        for (int i = 0; i < 8; i++) {
            vec3 sample_color = texture(screen_texture, SCREEN_UV + directions[i] * halo_pixel).rgb;
            float bright = max(max(sample_color.r, max(sample_color.g, sample_color.b)) - threshold, 0.0);
            halo += sample_color * bright;
        }
        color += halo * (halo_intensity * 0.022);
    }
    if (post_enabled) {
        color *= brightness;
        color = (color - 0.5) * contrast + 0.5;
        float luminance = dot(color, vec3(0.2126, 0.7152, 0.0722));
        color = mix(vec3(luminance), color, saturation);
        color *= vec3(1.0 + temperature * 0.13, 1.0 + tint * 0.08, 1.0 - temperature * 0.13);
        color.g *= 1.0 + tint * 0.08;
        float grain = hash21(floor(FRAGCOORD.xy / max(0.5, grain_scale))) - 0.5;
        color += grain * film_grain;
        if (posterize_levels > 1.5) {
            float ordered = fract(dot(floor(FRAGCOORD.xy), vec2(0.754877666, 0.569840296))) - 0.5;
            color += ordered * dither_amount / posterize_levels;
            color = floor(color * posterize_levels + 0.5) / posterize_levels;
        }
        vec2 centered = SCREEN_UV * 2.0 - 1.0;
        color *= 1.0 - vignette * smoothstep(0.25, 1.35, dot(centered, centered));
    }

    if (outline_enabled) {
        float dc = linear_depth(SCREEN_UV, INV_PROJECTION_MATRIX);
        vec4 packed_center = texture(normal_roughness_texture, SCREEN_UV);
        vec3 nc = packed_center.xyz * 2.0 - 1.0;
        vec2 offsets[4] = vec2[4](vec2(pixel.x, 0.0), vec2(-pixel.x, 0.0), vec2(0.0, pixel.y), vec2(0.0, -pixel.y));
        float depth_edge = 0.0;
        float normal_edge = 0.0;
        for (int i = 0; i < 4; i++) {
            float dn = linear_depth(SCREEN_UV + offsets[i], INV_PROJECTION_MATRIX);
            vec3 nn = texture(normal_roughness_texture, SCREEN_UV + offsets[i]).xyz * 2.0 - 1.0;
            depth_edge = max(depth_edge, abs(dc - dn) / max(1.0, min(dc, dn)));
            normal_edge = max(normal_edge, length(nc - nn));
        }
        float silhouette = smoothstep(depth_threshold, depth_threshold * 2.4, depth_edge) * silhouette_strength;
        float smooth_surface = 1.0 - smoothstep(0.64, 0.90, packed_center.w);
        float crease = smoothstep(normal_threshold, normal_threshold * 1.8, normal_edge) * crease_strength * smooth_surface;
        float fade = 1.0 / (1.0 + dc * distance_fade * 0.025);
        float edge = clamp(max(silhouette, crease) * fade * outline_opacity, 0.0, 1.0);
        vec3 luminous_reference = center;
        if (max(north.r, max(north.g, north.b)) > max(luminous_reference.r, max(luminous_reference.g, luminous_reference.b))) luminous_reference = north;
        if (max(south.r, max(south.g, south.b)) > max(luminous_reference.r, max(luminous_reference.g, luminous_reference.b))) luminous_reference = south;
        if (max(east.r, max(east.g, east.b)) > max(luminous_reference.r, max(luminous_reference.g, luminous_reference.b))) luminous_reference = east;
        if (max(west.r, max(west.g, west.b)) > max(luminous_reference.r, max(luminous_reference.g, luminous_reference.b))) luminous_reference = west;
        float luminous_peak = max(luminous_reference.r, max(luminous_reference.g, luminous_reference.b));
        float luminous_mask = smoothstep(1.0, 1.8, luminous_peak);
        vec3 luminous_outline = luminous_reference / max(1.0, luminous_peak) * mix(0.72, 0.28, emissive_edge_darkening);
        vec3 resolved_outline = mix(outline_color.rgb, luminous_outline, luminous_mask);
        color = mix(color, resolved_outline, edge);
    }
    ALBEDO = clamp(color, vec3(0.0), vec3(16.0));
}
