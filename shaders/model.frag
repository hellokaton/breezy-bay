#version 300 es
#include "common.glsl"
#include "surface.glsl"
precision highp sampler2DShadow;
in vec3 wp, norm, tint, shadePosition;
in float shine;
in vec3 local;
uniform sampler2DShadow shadowMap;
out vec4 frag;

float visibility(float factor) {
    vec3 s = shadePosition;
    if (any(greaterThan(abs(s-.5),vec3(.499)))) return 1.;
    s.z -= .000463+.001214*(1.-factor);
    vec2 d = vec2(1./float(textureSize(shadowMap,0).x),0.)*(kind==2 ? 3.4 : 1.28);
    return .23*texture(shadowMap,s) + .1925*(
        texture(shadowMap,vec3(s.xy+d.xy,s.z)) + texture(shadowMap,vec3(s.xy-d.xy,s.z)) +
        texture(shadowMap,vec3(s.xy+d.yx,s.z)) + texture(shadowMap,vec3(s.xy-d.yx,s.z)));
}

vec3 blueprint(vec3 normal, float facing, float vis) {
    float edge = pow(1.-facing,2.);
    vec3 tintLine = vec3(.21,.88,.99);
    if (kind <= 1 && tint.r > tint.g+.21) tintLine = vec3(1.,.63,.28);
    if (ink == 1) {
        float slope = .53+.34*facing;
        return tintLine*slope*(.64+.36*vis);
    }
    vec3 sheet = vec3(.018,.103,.149) + vec3(.005,.094,.13)*max(0.,normal.y);
    if (kind == 2) {
        vec2 coords = (wp.xz + vec2(mod(motion.y,256.),0.))*4.;
        sheet += tintLine*(.225*grid(coords)+.24*grid(coords*.25));
    }
    if (kind == 6 || kind == 3) sheet = mix(sheet,vec3(.031,.17,.252),.79);
    return sheet*(.54+.46*vis) + tintLine*edge*(kind <= 1 ? .13 : .035);
}

void main() {
    if (wp.y < -.908 && kind < 16) discard;
    float opacity = kind > 1 && kind < 16 ? 1.-smoothstep(.018,.50,space) : 1.;
    if (opacity < .002) discard;
    float mask = plan();
    if (ink == 1 && mask < .5) discard;
    vec3 N = normalize(norm), V = normalize(eye-wp);
    if (kind == 1 || kind == 5 || kind == 19) N = faceforward(N,-V,N);
    float distanceToEye = length(eye-wp);
    float facing = clamp(dot(N,V),0.,1.);
    float nl = max(0.,dot(N,sunDir));
    float vis = visibility(nl);
    if (mask >= .999 || ink == 1) {
        frag = vec4(finish(blueprint(N,facing,vis)),opacity);
        return;
    }
    vec3 base = tint;
    float ao = 1.;
    if (kind == 2) {
        vec2 road = wp.xz+vec2(mod(motion.y,800.),0.);
        base *= .958+.046*noise2(road*6.)+.037*noise2(road*39.);
        float f = sq((abs(wp.x)-1.)/.244)+sq(wp.z/.065);
        float g = sq(wp.x/1.35)+sq(wp.z/.36);
        ao -= .50*exp(-f*1.43)+.194*exp(-g*1.46);
        ao -= .09*smoothstep(1.56,1.82,abs(wp.z));
    }
    float y = N.y*.5+.5;
    vec3 bounce = mix(vec3(.84,.705,.635),vec3(.745,.889,1.),y);
    vec3 amb = mix(vec3(.764,.746,.706),vec3(.905,.977,1.07),y)*.739;
    amb *= daylight(vec3(1.),vec3(.831,.701,.925),vec3(.31,.414,.688));
    amb += bounce*.067;
    float wrap = max(0.,(dot(N,sunDir)+.24)/1.24);
    vec3 key = daylight(vec3(1.0,.952,.825),vec3(1.,.616,.329),vec3(.466,.773,1.));
    vec3 diff = amb+key*(.30*wrap*vis+.084*nl*vis);
    float fres = pow(1.-facing,3.7);
    float gl = clamp(shine,0.,1.);
    vec3 H = normalize(V+sunDir);
    float highlight = pow(max(dot(N,H),0.),mix(14.,112.,gl))*gl*vis;
    float edge = pow(max(dot(N,normalize(vec3(-.4,.64,-.65))),0.),3.)*.16;
    vec3 col = base*diff*ao;
    if (kind == 2) col *= .961;
    col += key*(highlight*.72+.035*gl*vis);
    col += vec3(1.,.97,.89)*(edge+.07*gl)*fres;
    if (shine > 1.9) col = tint*daylight(vec3(1.),vec3(1.,.93,.85),vec3(1.,.82,.51));
    if (shine > 2.4 && shine < 2.9) col = mix(tint,vec3(1.,.786,.292),night);
    if (kind == 3) col *= daylight(vec3(1.),vec3(.77,.635,.77),vec3(.28,.34,.62));
    if (kind == 6) {
        col = daylight(vec3(.86,.929,.961),vec3(1.,.62,.494),vec3(.056,.131,.264));
        col += max(0.,N.y)*daylight(vec3(.13),vec3(.11,.21,.16),vec3(.067,.107,.161));
    }
    if (night > .001) {
        if (kind <= 1) {
            // Warm reflected light from the promenade keeps the face legible.
            col += base*vec3(.63,.358,.152)*night*max(.0,dot(N,normalize(vec3(.65,.22,.92))));
            col += vec3(.19,.474,.68)*fres*night*max(.0,N.y);
        }
        if (kind == 2) {
            vec2 pool = (wp.xz-vec2(2.19,0.))*vec2(.78,2.16);
            col += vec3(.74,.49,.16)*night*exp(-dot(pool,pool));
        }
        if (kind == 9) col += vec3(1.,.61,.21)*night*exp(-length(wp-tower)*2.23);
    }
    float fog = smoothstep(6.8,73.,distanceToEye)*.6;
    if (kind == 12) {
        vec3 paint = daylight(tint,tint*vec3(1.,.776,.816),tint*vec3(.27,.403,.74));
        col = mix(col,paint,.84);
        fog = .06+.77*(1.-smoothstep(-1.7,6.2,wp.y));
    }
    if (kind == 13) {
        col += tint*.09;
    }
    if (kind == 15) col = tint*(1.-.23*night);
    if (kind == 3) fog = mix(.41,.92,smoothstep(43.,100.,distanceToEye));
    vec3 air = daylight(vec3(.701,.855,.934),vec3(.962,.617,.549),vec3(.081,.189,.354));
    if (kind != 6 && kind < 16) col = mix(col,air,fog);
    if (kind == 2) col = mix(col,air,smoothstep(13.,52.,distanceToEye));
    if (kind == 7) col = daylight(vec3(.945,1.,.992),vec3(1.,.811,.583),vec3(.201,.82,.897))
                           *(.915+.08*sin(wp.x*2.+clockTime));
    if (kind >= 16) {
        float glow = pow(1.-facing,2.17);
        if (kind == 16) {
            vec2 uv = local.xy + local.z*vec2(.153,.211);
            float swell = noise2(uv*vec2(5.,8.)+vec2(.21*clockTime,.0));
            float wave = noise2(uv*vec2(16.,37.)+vec2(.1,-.64)*clockTime+swell*.83);
            vec3 shallow = daylight(vec3(.035,.833,.84),vec3(.29,.53,.74),vec3(.07,.479,.706));
            vec3 deep = daylight(vec3(.021,.237,.682),vec3(.182,.149,.498),vec3(.02,.108,.449));
            col = mix(deep,shallow,clamp(.24+.353*N.y+.167*nl+.31*swell+.093*wave,0.,1.));
            col += vec3(.073,.125,.158)*smoothstep(.31,.87,wave);
            col += vec3(.5,.83,.85)*smoothstep(.756,.89,wave)*(.596+.43*swell);
            col += vec3(.229,.596,.715)*glow;
            col += vec3(1.,.95,.76)*.44*pow(max(0.,dot(N,H)),48.);
        } else if (kind == 17) {
            col *= .65+.35*vis;
        } else if (kind == 20) {
            col = daylight(vec3(.84,.887,1.),vec3(1.,.72,.69),vec3(.40,.6,.88))*(.846+.153*N.y);
        } else if (kind == 21 && shine < 1.9) {
            float band = .55+.29*sin(22.*local.y+.31*sin(local.x*5.))+.14*sin(45.*local.y);
            col = mix(vec3(.931,.296,.263),vec3(1.,.855,.51),band)*(.59+.53*wrap);
            col += vec3(1.,.58,.28)*glow*.63;
        } else {
            col += vec3(.18,.307,.48)*glow;
        }
    }
    vec3 hot = max(col-.833,vec3(0.));
    col = min(vec3(.833),col)+.175*(1.-exp(-hot*5.85));
    if (mask > .0) col = mix(col,blueprint(N,facing,vis),mask);
    frag = vec4(finish(col),opacity);
}
