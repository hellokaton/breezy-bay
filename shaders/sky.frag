#version 300 es
#include "common.glsl"
#include "surface.glsl"
in vec2 ndc;
out vec4 frag;

// All directions are in world space so stars stay fixed when the camera orbits.
vec3 stars(vec3 ray) {
    vec2 uv = vec2(atan(ray.x,-ray.z),asin(ray.y));
    vec2 tile = uv * 29.;
    vec2 id = floor(tile);
    float h = hash21(id);
    vec2 offset = vec2(hash21(id+13.3),hash21(id+28.7));
    vec2 q = fract(tile)-mix(vec2(.2),vec2(.8),offset);
    float twinkle = .68+.32*sin(clockTime*(2.+3.*h)+123.*h);
    float point = spark(q,.17+.26*offset.y)*twinkle*step(.38,h);
    float phase = mod(clockTime+.8,6.6);
    vec2 meteor = uv-vec2(-.08-.65*phase,.225-.19*phase);
    vec2 path = vec2(dot(meteor,vec2(.96,.28)),dot(meteor,vec2(-.28,.96)));
    float streak = smoothstep(-.001,0.,path.x)*exp(-max(0.,path.x)*24.-abs(path.y)*1900.);
    float tail = (streak+spark(meteor,.014))*smoothstep(0.,.13,phase)*(1.-smoothstep(.64,.93,phase));
    return (mix(vec3(.64,.81,1.),vec3(1.,.92,.68),offset.x)*point + tail*vec3(.68,.91,1.))
           *mix(smoothstep(.016,.095,ray.y),1.,smoothstep(.12,.8,space));
}

vec3 water(vec3 ray, vec3 light, vec3 horizon) {
    float depth = (eye.y+.91)/-ray.y;
    vec2 world = eye.xz+ray.xz*depth;
    vec2 p = world+vec2(mod(motion.y*.27,768.),0.);
    vec2 u = mat2(.94,-.342,.342,.94)*p*vec2(1.92,3.35);
    float t = clockTime*.41;
    float swell = noise2(p*.27+vec2(0.,t*.33));
    float roll = noise2(u*vec2(.6,.52)+vec2(t*.62,-t)+swell*.9);
    float wave = noise2(u*vec2(1.76,1.243)+vec2(-t,t*1.5)+roll*1.17);
    float crest = noise2(u*vec2(3.15,1.667)+vec2(-t*1.3,t*1.9)+wave*1.2);
    float fade = smoothstep(4.,34.,depth);
    float glint = smoothstep(.804,.943,crest*.78+roll*.22)+.323*smoothstep(.78,.946,wave);
    float beam = pow(max(0.,dot(normalize(ray.xz),normalize(light.xz))),94.);
    float flicker = smoothstep(.517,.842,roll*.36+wave*.39+crest*.25);
    vec3 sea = daylight(mix(vec3(.055,.79,.747),vec3(.018,.452,.717),fade),
                        mix(vec3(.3,.60,.674),vec3(.285,.264,.54),fade),
                        mix(vec3(.013,.252,.365),vec3(.017,.091,.227),fade));
    sea = mix(sea,daylight(mix(vec3(.159,.724,.791),vec3(.204,.399,.693),fade),vec3(.48,.374,.592),vec3(.055,.123,.25)),route);
    sea += (vec3(.09,.122,.113)*(roll-.46)+vec3(.114,.093,.068)*(swell-.46))*(1.-.5*night);
    sea += vec3(.1,.17,.17)*smoothstep(.57,.87,wave)*.47;
    vec3 foam = daylight(vec3(.925,1.,1.),vec3(1.,.859,.679),vec3(.19,.708,.822));
    vec3 gleam = daylight(vec3(.73,.66,.49),vec3(1.42,.87,.35),vec3(.47,.95,1.12));
    sea += gleam*beam*(flicker+.096);
    sea = mix(sea,foam,clamp(glint*(.86+.6*beam),0.,.97));
    // Shimmer under the sail and the lantern on the headland.
    vec2 shore = normalize(tower.xz-eye.xz);
    float across = dot(world-eye.xz,vec2(-shore.y,shore.x))+(wave-.5)*1.07;
    sea += (1.-route)*night*vec3(1.,.572,.16)*exp(-abs(across)*1.41)*(.18+flicker)*step(tower.z,world.y);
    float foot = length((world-boat.xz+vec2(.32,-.21)) * vec2(.6,1.5));
    sea *= 1.-.31*exp(-sq(foot)*1.7);
    sea = mix(sea,horizon,.64*smoothstep(53.,200.,depth)+.36*smoothstep(115.,380.,depth));
    if (reveal > .0) {
        float chart = (.22*grid(p*.68)+.27*grid(p*.17))*(1.-smoothstep(17.,80.,depth));
        sea = mix(sea,vec3(.016,.10,.16)+vec3(.065,.49,.59)*(chart+.22*wave+.46*glint),plan());
    }
    return sea;
}

vec3 cosmos(vec3 ray) {
    vec2 st = vec2(atan(ray.x,-ray.z),asin(ray.y));
    vec2 p = st * 4.1;
    float cloud = .49*noise2(p);
    p = mat2(1.81,-.87,.87,1.81)*p;
    cloud += .265*noise2(p)+.134*noise2(p*2.11)+.078*noise2(p*4.39)+.033*noise2(p*8.24);
    float spiral = exp(-sq((st.y-.332*st.x+.043+(cloud-.4)*.551)*4.44));
    vec3 deep = daylight(vec3(.046,.066,.211),vec3(.114,.046,.214),vec3(.012,.021,.114));
    vec3 gas = mix(vec3(.131,.401,.772),vec3(.687,.214,.602),smoothstep(-.55,.12,st.x));
    vec3 color = deep + gas*(max(0.,cloud-.26)*spiral+.082);
    vec3 center = normalize(vec3(0.,-2.36,0.)-eye);
    float r = length(ray-center)*length(eye-vec3(0.,-2.36,0.));
    color += vec3(.049,.331,.71)*exp(-max(0.,r-2.44)*2.9);
    color += stars(ray)*1.28;
    vec2 dust = st*85.;
    float h = hash21(floor(dust));
    vec2 speck = fract(dust)-.26-.48*fract(vec2(42.78,93.7)*h);
    color += (1.-smoothstep(.008,.087,length(speck)))*step(.77,h)*(.27+.54*spiral);
    return color;
}

vec3 orbitalSky(vec3 ray) {
    vec3 sky = cosmos(ray);
    if (reveal < .001) return sky;
    vec2 chart = gl_FragCoord.xy/max(26.,resolution.y*.047);
    return mix(sky,sky*.42+vec3(.015,.11,.14)*grid(chart),plan());
}

void main() {
    vec3 ray = normalize(forwardAxis+ndc.x*lens.x*rightAxis+ndc.y*lens.y*upAxis);
    if (space >= .74) {
        frag = vec4(finish(orbitalSky(ray)),1.);
        return;
    }
    float phone = 1.-smoothstep(.55,1.05,resolution.x/resolution.y);
    vec3 light = normalize(vec3(.026-.038*night-.452*route+phone*(-.208+.308*route),
                                .078-sunset*.046+night*.058-phone*.045,-1.));
    float sun = length(ray-light);
    vec3 horizon = daylight(vec3(1.,.96,.825),vec3(1.,.78,.489),vec3(.266,.443,.586));
    vec3 blue = daylight(vec3(.082,.525,.865),vec3(.238,.211,.555),vec3(.012,.031,.124));
    vec3 mid = daylight(vec3(.555,.849,.963),vec3(1.,.464,.419),vec3(.071,.191,.383));
    blue = mix(blue,daylight(vec3(.32,.60,.916),vec3(.276,.153,.482),vec3(.042,.033,.164)),route);
    mid = mix(mid,daylight(vec3(1.,.787,.856),vec3(1.,.573,.527),vec3(.159,.169,.429)),route);
    vec3 sky = mix(horizon,mid,smoothstep(-.045,.066,ray.y));
    sky = mix(sky,blue,smoothstep(.006,.201,ray.y));
    if (night > .001) sky += stars(ray)*night;
    sky += daylight(vec3(1.,.8,.4),vec3(1.,.725,.33),vec3(.31,.62,1.)) *
           (.18*exp(-sun*9.5)+.36*exp(-sun*26.));
    float radius = .025+.014*sunset-.014*night-.002*phone;
    vec3 disk = daylight(vec3(1.,.994,.826),vec3(1.,.94,.61),vec3(.91,.975,1.));
    disk = mix(disk,vec3(1.,.39,.381),route*(1.-night));
    sky = mix(sky,disk,1.-smoothstep(radius-.001,radius+.001,sun));
    if (reveal > .0) {
        vec2 sheet = gl_FragCoord.xy / max(26.,resolution.y*.047);
        vec3 draft = vec3(.019,.084,.15)+vec3(.012,.104,.137)*(1.-ndc.y);
        draft += vec3(.024,.127,.153)*(grid(sheet)+.66*grid(sheet*.2));
        draft += vec3(.24,.9,1.)*(1.-smoothstep(.0004,.0015,abs(sun-radius)));
        sky = mix(sky,draft,plan());
    }
    if (ray.y < -.0001 && eye.y > -.90) sky = water(ray,light,horizon);
    if (night > .001 && reveal < 1.) {
        vec3 direct = tower-eye;
        vec2 along = vec2(dot(ray-normalize(direct),rightAxis),dot(ray-normalize(direct),upAxis));
        float pulse = .64+.36*cos(clockTime*1.88);
        float spread = .0015+.11*abs(along.x);
        float beam = exp(-abs(along.y+.039*along.x)/spread-abs(along.x)*13.);
        float halo = .66*exp(-length(along)*70.)+.28*exp(-length(along)*21.);
        float front = smoothstep(.975,1.,dot(ray,normalize(direct)));
        sky += (1.-route)*vec3(1.,.746,.364)*(halo+beam*.45)*pulse*night*front*(1.-plan());
    }
    if (space > .0) {
        sky = mix(sky,orbitalSky(ray),smoothstep(.031,.74,space));
    }
    frag = vec4(finish(sky),1.);
}
