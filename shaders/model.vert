#version 300 es
#include "common.glsl"
#include "vertex.glsl"

out vec3 wp, norm, tint, shadePosition;
out float shine;
out vec3 local;
void main() {
    local = position;
    wp = (model*vec4(warp(position),1.)).xyz;
    mat3 m = mat3(model);
    vec3 scale2 = vec3(dot(m[0],m[0]),dot(m[1],m[1]),dot(m[2],m[2]));
    norm = normalize(m*(normal/max(vec3(.00001),scale2)));
    tint = colour;
    shine = gloss;
    vec3 delta = wp-eye;
    float z = dot(delta,forwardAxis);
    gl_Position = vec4(dot(delta,rightAxis)/lens.x, dot(delta,upAxis)/lens.y,
                       1.00031*z-.08001, z);
    if (ink == 1) gl_Position.z -= .00016;
    shadePosition = lightSpace(wp)*.5+.5;
}
