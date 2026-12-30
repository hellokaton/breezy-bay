#version 300 es
#include "common.glsl"
#include "vertex.glsl"
void main() {
    gl_Position = vec4(lightSpace((model*vec4(warp(position),1.)).xyz), 1.);
}
