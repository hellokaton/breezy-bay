layout(location=0) in vec3 position;
layout(location=1) in vec3 normal;
layout(location=2) in vec3 colour;
layout(location=3) in float gloss;
uniform mat4 model;

vec3 warp(vec3 p) {
    if (kind == 1) {
        float f = clamp(-p.x, 0., 1.25);
        float sag = 1.-motion.z;
        p.y += f*(motion.w + .065*sin(f*7.4-clockTime*4.8) + .035*sin(f*14.-clockTime*7.8)) - sag*f*f*.335;
        p.x += .096*f*f*sag;
        p.z += f*(.078*sin(f*6.7-clockTime*3.4) + .19*sag);
    } else if (kind == 15) {
        // One 8 x 5 mesh per petal. Wrap its centre so a seam never splits a face.
        float i = float(gl_VertexID / 40);
        vec3 seed = fract(vec3(.75487766, .56984029, .41743073)*(i+.57));
        float t = clockTime;
        float y = mod(seed.y*6.8-.70*t+.214*sin(t+seed.z*12.),6.8)-.9;
        float x = mod(seed.x*16.-.68*motion.y-1.19*t+.328*sin(seed.z*9.+t*1.3),16.)-8.;
        float a = t*(2.1+seed.x)+i;
        p.xy = mat2(cos(a),sin(a),-sin(a),cos(a))*p.xy;
        p += vec3(x,y,4.*seed.z-2.8+.243*sin(t*1.38+.72*y));
    } else if (kind == 4) {
        p.x += .055*max(p.y,0.)*sin(clockTime*2.3 + p.z*3. + p.x*.83);
    }
    return p;
}
