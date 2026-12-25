import * as T from 'three';
import { AIR, SKYLOOK, VN, air } from './air';
import type { Theme } from './themes';

/** Shared by every material that moves. */
export const clock = { uTime: { value: 0 }, /** Where the hero's chest is; w fades the see-through walls in and out. */ uBird: { value: new T.Vector4(0, -99, 0, 0) } };

/** Things right in front of the lens, or walls between the lens and the hero, dissolve instead of blocking the view. */
export const NEAR = /* glsl */ `{
  vec3 wf=normalize(cross(dFdx(vWp),dFdy(vWp)));
  vec3 cb=uBird.xyz-cameraPosition, q=vWp-cameraPosition; float keep=smoothstep(.35,1.5,length(q)); float cl=length(cb), al=dot(q,cb)/cl, off=length(q-cb*al/cl);
  float wall=uBird.w*(1.-smoothstep(.8,1.7,off))*step(al,cl-.75)*(1.-step(.86,abs(wf.y)));
  keep=min(keep,1.-wall*.88);
  if(keep<1.&&keep<=fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715))))) discard;
}`;

/** Reading the weathered surfaces: from three sides at once, or along the grain of a plank. */
const SURF = /* glsl */ `
uniform highp sampler2DArray uSurf; uniform float uSnow; uniform vec3 uSnowC;
vec4 tri(float layer, vec3 p, vec3 n, float k){ vec3 w=pow(abs(n),vec3(5.)); w/=w.x+w.y+w.z;
  vec3 a=texture(uSurf,vec3(p.zy,layer)).rgb, b=texture(uSurf,vec3(p.xz,layer)).rgb, c=texture(uSurf,vec3(p.xy,layer)).rgb;
  vec2 x=a.xy*2.-1., y=b.xy*2.-1., z=c.xy*2.-1.;
  return vec4(normalize(n+k*(vec3(0.,x.y,x.x)*w.x+vec3(y.x,0.,y.y)*w.y+vec3(z.x,z.y,0.)*w.z)),dot(vec3(a.b,b.b,c.b),w)); }
vec3 lean(vec3 n, vec2 uv, vec2 t){ vec3 e=-vViewPosition, q0=dFdx(e), q1=dFdy(e); vec2 s0=dFdx(uv), s1=dFdy(uv); vec3 a=cross(q1,n), b=cross(n,q0);
  vec3 X=a*s0.x+b*s1.x, Y=a*s0.y+b*s1.y; float d=max(dot(X,X),dot(Y,Y)); if(d<=0.) return n; d=inversesqrt(d); return normalize(X*d*t.x+Y*d*t.y+n); }`;

/** Snow settles on whatever faces the sky and is not under a roof, and keeps to the hollows where it is thin. */
const SNOW = (cling: string, K: string) => /* glsl */ `{
  float lie=wn.y+(hgt-.5)*.42+(vn(vWp.xz*.55*${K})-.5)*.5+(vn(vWp.xz*2.3*${K})-.5)*.16;
  float sn=smoothstep(.62,.8,lie+${cling})*smoothstep(.3,.62,ao)*uSnow;
  vec4 s=tri(1.,vWp*.34*${K},vec3(0.,1.,0.),.55); vec3 sw=normalize(mix(wn,s.xyz,.45));
  diffuseColor.rgb=mix(diffuseColor.rgb,uSnowC*(.7+.3*ao)*(.86+.2*s.w),sn); wn=normalize(mix(wn,sw,sn)); roughnessFactor=mix(roughnessFactor,.58,sn);
}`;

const TOVIEW = 'normal=normalize((viewMatrix*vec4(wn,0.)).xyz);';
const TOWORLD = 'vec3 wn=normalize(inverseTransformDirection(normal,viewMatrix)); float gd=length(vViewPosition), hgt=.5;';

type Hook = { vertPars?: string; vert?: string; fragPars?: string; color?: string; /** Bend the normal, change colour or roughness. */ surf?: string; end?: string; haze?: boolean };

/** Patch a stock material so it keeps lights and shadows, and stands in our air. `wp` is the undisplaced world position. */
export function patch<M extends T.Material>(m: M, key: string, h: Hook, uniforms: Record<string, T.IUniform> = {}): M {
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, clock, air, uniforms);
    s.vertexShader = s.vertexShader
      .replace('#include <common>', `#include <common>\nuniform float uTime; varying vec3 vWp;\n${h.vertPars ?? ''}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        #ifdef USE_INSTANCING
          vec3 wp=(modelMatrix*instanceMatrix*vec4(position,1.)).xyz;
        #else
          vec3 wp=(modelMatrix*vec4(position,1.)).xyz;
        #endif
        vWp=wp;\n${h.vert ?? ''}`);
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', `#include <common>\nuniform float uTime; uniform vec4 uBird; varying vec3 vWp;\n${VN}\n${AIR}`)
      .replace('void main() {', `${h.surf ? SURF : ''}\n${h.fragPars ?? ''}\nvoid main() {`)
      .replace('#include <color_fragment>', `float ao=1.;
        #if defined( USE_COLOR_ALPHA )
          diffuseColor.rgb*=vColor.rgb; ao=vColor.a;
        #elif defined( USE_COLOR ) || defined( USE_INSTANCING_COLOR )
          diffuseColor.rgb*=vColor.rgb;
        #endif
        ${h.color ?? ''}`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n${h.surf ?? ''}`)
      .replace('#include <opaque_fragment>', `${h.end ?? ''}\n${h.haze === false ? '' : 'outgoingLight=inAir(outgoingLight,vWp);'}\n#include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => key;
  return m;
}

export type Kit = Record<string, T.Material>;

/** Bare earth as a texture, so that water knows how deep it is. */
export interface Bed { map: T.Texture; size: number }

export function makeKit(theme: Theme, env: T.Texture | null, mini = false, bed: Bed | null = null): Kit {
  // Displacement is written in world units; meshes are quantized, so undo the node scale.
  const scale = 'float ms=length(modelMatrix[0].xyz);';
  const amp = mini ? '0.1' : '1.0', K = mini ? '5.0' : '1.0', near = mini ? '' : NEAR, tag = mini ? 'm' : '';
  const std = (o: T.MeshStandardMaterialParameters = {}) => new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.92, metalness: 0, envMap: env, envMapIntensity: 0.25, ...o });
  const kit: Kit = {
    stone: patch(std({ roughness: 0.86 }), 'stone' + tag, {
      color: near,
      surf: `{ ${TOWORLD} vec4 a=tri(0.,vWp*.21*${K},wn,1.15); float far=smoothstep(34.,6.,gd); vec4 b=tri(0.,vWp*.83*${K}+.37,a.xyz,.6*far); wn=b.xyz; hgt=mix(a.w,b.w,.35*far);
        diffuseColor.rgb*=(.5+.95*hgt)*(.86+.28*vn(vWp.xz*.4+vWp.y*.3)); diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(.72,.8,.7),smoothstep(.55,.75,vn(vWp.xz*.9+vWp.y))*.5);
        roughnessFactor=.62+.34*hgt; ${SNOW('.04', K)} ${TOVIEW} }`,
    }),
    wood: patch(std({ roughness: 0.8 }), 'wood' + tag, {
      vertPars: 'varying vec2 vGr;', vert: 'vGr=uv*32.-12.;', fragPars: 'varying vec2 vGr;', color: near,
      surf: `{ vec3 g=texture(uSurf,vec3(vGr,2.)).rgb; float gd0=length(vViewPosition); vec3 g2=texture(uSurf,vec3(vGr*vec2(1.7,2.9)+.3,2.)).rgb;
        normal=lean(normal,vGr,(g.xy*2.-1.)*.75+(g2.xy*2.-1.)*.4*smoothstep(18.,3.,gd0)); ${TOWORLD} hgt=mix(g.b,g2.b,.3);
        diffuseColor.rgb*=(.42+.92*hgt)*(.84+.3*vn(vWp.xz*1.3+vWp.y*.8)); roughnessFactor=.66+.3*hgt; ${SNOW('.0', K)} ${TOVIEW} }`,
    }),
    thatch: patch(std({ roughness: 0.95 }), 'thatch' + tag, {
      vertPars: 'varying vec2 vGr;', vert: 'vGr=uv*32.-12.;', fragPars: 'varying vec2 vGr;', color: near,
      surf: `{ vec2 q=vGr.yx*vec2(1.,1.6); vec3 g=texture(uSurf,vec3(q,2.)).rgb; normal=lean(normal,q,(g.xy*2.-1.)*1.1); ${TOWORLD} hgt=g.b;
        diffuseColor.rgb*=.4+.95*hgt; ${SNOW('.24', K)} ${TOVIEW} }`,
    }),
    matte: patch(std(), 'matte' + tag, {
      color: near,
      surf: `{ ${TOWORLD} vec4 a=tri(4.,vWp*1.25*${K},wn,.5*smoothstep(26.,5.,gd)); wn=a.xyz; hgt=a.w; diffuseColor.rgb*=(.72+.5*mix(.5,hgt,smoothstep(40.,8.,gd)))*(.88+.22*vn(vWp.xz*1.1+vWp.y)); ${SNOW('-.04', K)} ${TOVIEW} }`,
    }),
    ground: patch(std({ roughness: 0.95 }), 'ground' + tag, {
      surf: `{ ${TOWORLD} float steep=smoothstep(.84,.66,wn.y+(vn(vWp.xz*.8)-.5)*.12), far=smoothstep(46.,8.,gd);
        vec4 e=tri(3.,vWp*.36*${K},wn,.95), e2=tri(3.,vWp*1.3*${K}+.41,wn,.6*far), r=tri(0.,vWp*.17*${K},wn,1.2);
        vec3 en=normalize(e.xyz+e2.xyz-wn); wn=normalize(mix(en,r.xyz,steep)); hgt=mix(mix(e.w,e2.w,.4*far),r.w,steep);
        vec3 b=diffuseColor.rgb; float mx=max(b.r,max(b.g,b.b)), sat=(mx-min(b.r,min(b.g,b.b)))/max(mx,.001), trod=smoothstep(.42,.62,sat)*step(b.b,b.g)*step(b.g,b.r*.86);
        diffuseColor.rgb*=(.45+1.*hgt)*(.8+.4*vn(vWp.xz*.23)); roughnessFactor=mix(.95,.8,trod); ${SNOW('.12-trod*.42', K)} ${TOVIEW} }`,
    }),
    grass: patch(std({ side: T.DoubleSide }), 'grass', {
      vert: `${scale} float sw=sin(uTime*1.9+wp.x*.7+wp.z*.5)*.05+sin(uTime*.9-wp.x*.16-wp.z*.11)*.05; vec2 gd=wp.xz-uBird.xz; float gl=length(gd);
        transformed.xz+=(vec2(sw,sw*.6)+gd/max(gl,.05)*(1.-smoothstep(.2,.8,gl))*step(abs(wp.y-uBird.y+.6),1.)*.22)/ms;`,
      vertPars: 'uniform vec4 uBird;',
    }),
    messenger: patch(std({ emissive: '#3a1408', emissiveIntensity: 0.6 }), 'messenger', {}),
    leaf: patch(std(), 'leaf' + tag, {
      vert: `${scale} float sw=sin(uTime*1.3+wp.x*.35+wp.z*.27)*.6+sin(uTime*2.7+wp.x*.9+wp.y*.6)*.25; transformed.xz+=vec2(.055,.035)*sw*${amp}/ms;`,
      color: near,
      surf: `{ ${TOWORLD} vec4 a=tri(4.,vWp*.8*${K},wn,.6); wn=a.xyz; hgt=a.w; diffuseColor.rgb*=(.66+.55*hgt)*(.82+.36*vn(vWp.xz*1.7+vWp.y*1.3)); ${SNOW('.02', K)} ${TOVIEW} }`,
    }),
    gold: patch(std({ metalness: 0.85, roughness: 0.4, envMapIntensity: 1.6 }), 'gold' + tag, {
      color: near,
      surf: `{ ${TOWORLD} vec4 a=tri(1.,vWp*1.1*${K},wn,.5); wn=a.xyz; hgt=a.w; float worn=vn(vWp.xz*3.+vWp.y*4.); diffuseColor.rgb*=.62+.5*worn; roughnessFactor=.3+.35*(1.-worn); ${TOVIEW} }`,
    }),
    ice: patch(std({ roughness: 0.2, envMapIntensity: mini ? 0.5 : 1 }), 'ice' + tag, {
      color: near,
      surf: `{ ${TOWORLD} vec4 a=tri(0.,vWp*.3*${K},wn,.35); wn=a.xyz; hgt=a.w; diffuseColor.rgb*=.6+.6*hgt; ${SNOW('-.02', K)} ${TOVIEW} }`,
      end: `float fr=pow(1.-abs(dot(normalize(vViewPosition),normal)),2.5); outgoingLight+=diffuseColor.rgb*(skyBase(vec3(0.,.5,0.))*.35+uHor*fr*.7);`,
    }),
    glass: patch(std({ roughness: 0.08, envMapIntensity: 1.4, transparent: true, opacity: 0.34, depthWrite: false, side: T.DoubleSide }), 'glass', {
      end: `float fr=pow(1.-abs(dot(normalize(vViewPosition),normal)),2.); outgoingLight+=(uHor*.6+vec3(.15,.22,.26))*fr; diffuseColor.a=mix(.34,.85,fr);`,
    }),
    water: patch(std({ roughness: 0.1, envMapIntensity: 0, transparent: !!bed }), 'water' + tag + (bed ? 'bed' : ''), {
      vert: `${scale} transformed.y+=(sin(wp.x*.55+uTime*1.1)+sin(wp.z*.7-uTime*.9+wp.x*.3))*${bed ? '.03' : '.09'}*${amp}/ms;`,
      fragPars: `${SKYLOOK} ${bed ? 'uniform sampler2D uBed; uniform float uBedSize;' : ''} float wLevel,wFoam;`,
      color: `vec3 wf=normalize(cross(dFdx(vWp),dFdy(vWp))); wLevel=step(.8,abs(wf.y)); wFoam=0.; float depth=9.; ${bed ? 'depth=mix(9.,vWp.y-texture2D(uBed,vWp.xz/uBedSize+.5).r,wLevel);' : ''}
        float rip=fbm(vWp.xz*.9*${K}+vec2(uTime*.09,-uTime*.12)), fine=vn(vWp.xz*3.4*${K}+vec2(-uTime*.35,uTime*.28));
        vec3 tint=diffuseColor.rgb; diffuseColor.rgb=mix(tint*.75,tint*.16,smoothstep(.1,2.2,depth))*(.8+.4*rip);
        float edge=depth+(rip-.5)*.34+(fine-.5)*.1, wave=fract(depth*1.5-uTime*.16+rip*.5);
        wFoam=max(smoothstep(.16,.04,edge),smoothstep(.88,.97,wave)*smoothstep(1.,.25,depth)*smoothstep(.4,.62,fine)*.5);
        wFoam=max(wFoam,(1.-wLevel)*smoothstep(.4,.75,vn(vec2((vWp.x+vWp.z)*2.6*${K},vWp.y*.55*${K}+uTime*2.6)))*.8);
        diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.8,.88,.9),wFoam*.8); diffuseColor.a=${bed ? 'mix(smoothstep(-.02,.6,depth)*.6+.36,1.,max(wFoam,1.-wLevel))' : '1.'};`,
      surf: `{ ${TOWORLD} vec2 q=vWp.xz*${K}; vec2 a=texture(uSurf,vec3(q*.11+uTime*vec2(.011,.007),1.)).xy+texture(uSurf,vec3(q*.27-uTime*vec2(.013,.019),1.)).xy-1.; wn=normalize(wn+vec3(a.x,0.,a.y)*.5*wLevel); ${TOVIEW} roughnessFactor=mix(.12,.8,wFoam); }`,
      end: `{ vec3 vd=normalize(vWp-cameraPosition), wn=normalize(inverseTransformDirection(normal,viewMatrix)); vec3 rd=reflect(vd,wn); rd.y=abs(rd.y); float fr=.03+.97*pow(1.-max(dot(-vd,wn),0.),5.);
        outgoingLight+=skyLook(rd)*fr*(1.-wFoam)*mix(.4,1.,wLevel); }`,
    }, bed ? { uBed: { value: bed.map }, uBedSize: { value: bed.size } } : {}),
    lava: patch(new T.MeshBasicMaterial({ vertexColors: true }), 'lava' + tag, {
      color: `vec2 q=vWp.xz*.34*${K}+vec2(0.,vWp.y*.3); float n=fbm(q+vec2(uTime*.05,uTime*.03)+fbm(q*1.7-uTime*.04)), v=abs(fbm(q*2.6+n)-.5);
        float crust=smoothstep(.34,.58,n); diffuseColor.rgb=mix(vec3(3.4,1.25,.22),vec3(1.5,.2,.02),crust); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.03,.014,.012),smoothstep(.5,.66,n)*smoothstep(.015,.06,v));`,
    }),
    glow: patch(new T.MeshBasicMaterial({ vertexColors: true }), 'glow' + tag, { color: `${near} diffuseColor.rgb*=${mini ? '1.7' : '2.3'}+.25*sin(uTime*2.2+vWp.x*.7+vWp.z);` }),
    bifrost: patch(new T.MeshBasicMaterial({ vertexColors: true, transparent: true, opacity: 0.86, side: T.DoubleSide, depthWrite: false }), 'bifrost', {
      color: `float sh=fbm(vec2(vWp.x*.8,vWp.z*.12+uTime*.6)); diffuseColor.rgb*=.7+sh*1.1; diffuseColor.a*=smoothstep(135.,60.,vWp.z)*(.4+sh*.7);`,
    }),
    beam: patch(new T.MeshBasicMaterial({ color: '#ff5a5a', transparent: true, opacity: 0.3, blending: T.AdditiveBlending, depthWrite: false, side: T.DoubleSide }), 'beam', { color: 'diffuseColor.a*=.55+.45*sin(uTime*3.);', haze: false }),
    cloud: patch(std(), 'cloud' + tag, { end: 'outgoingLight=mix(outgoingLight,skyBase(vec3(0.,.12,0.)),.45);' }),
  };
  kit.fir = kit.crown = kit.leaf;
  void theme;
  return kit;
}

/** Wool, leather and skin. The weave is read in the pose the figure was modelled in, so it travels with the limbs. */
export function folkMaterial() {
  return patch(new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.86, metalness: 0 }), 'folk', {
    vertPars: 'varying vec3 vBp,vBn;', vert: 'vBp=position; vBn=normal;', fragPars: 'varying vec3 vBp,vBn;',
    color: `{ float keep=smoothstep(.3,1.,length(vViewPosition)); if(keep<1.&&keep<=fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715))))) discard; }`,
    surf: `{ float gd=length(vViewPosition); vec3 bn=normalize(vBn); float face=smoothstep(1.5,1.6,vBp.y); vec4 a=tri(4.,vBp*2.6,bn,1.), b=tri(0.,vBp*1.1,bn,1.); float hh=mix(a.w*.3+b.w*.7,.5,face);
      vec2 dh=vec2(dFdx(hh),dFdy(hh))*.0075*smoothstep(12.,3.,gd); vec3 sx=dFdx(-vViewPosition), sy=dFdy(-vViewPosition), r1=cross(sy,normal), r2=cross(normal,sx); float dt=dot(sx,r1); vec3 gr=sign(dt)*(dh.x*r1+dh.y*r2); normal=normalize(abs(dt)*normal-gr);
      vec3 c=diffuseColor.rgb; float l=dot(c,vec3(.3,.59,.11)); c=mix(vec3(l),c,mix(.74,.86,face)); diffuseColor.rgb=c*mix(.58+.5*hh,.86,face); roughnessFactor=.7+.25*hh; }`,
    end: 'float fr=pow(1.-abs(dot(normalize(vViewPosition),normal)),3.); outgoingLight+=outgoingLight*fr*.5+skyBase(vec3(0.,.35,0.))*fr*.18;',
  });
}
/** The dead: you can see the mist through them. */
export function ghostMaterial() {
  return patch(new T.MeshStandardMaterial({ vertexColors: true, transparent: true, opacity: 0.4, emissive: '#1f5a48', roughness: 0.9 }), 'ghost', {
    end: `float fr=pow(1.-abs(dot(normalize(vViewPosition),normal)),1.6); outgoingLight+=vec3(.3,.85,.65)*fr*.7; diffuseColor.a=.4*(.45+fr*1.1)*(.75+.25*sin(uTime*1.3+vWp.y*3.));`,
  });
}

/** Huginn: dark feathers with a rim of whatever sky he is under. */
export function ravenMaterial(rim: T.Color) {
  return patch(new T.MeshStandardMaterial({ vertexColors: true, side: T.DoubleSide, roughness: 0.5 }), 'raven', {
    fragPars: 'uniform vec3 uRim;',
    end: `float fr=pow(1.-abs(dot(normalize(vViewPosition),normal)),2.2); outgoingLight+=uRim*(fr*.3+.02);`,
  }, { uRim: { value: rim } });
}

/** Swap Blender's materials (named m_<key>) for ours. */
export function dress(root: T.Object3D, kit: Kit, shadows = true) {
  root.traverse((o) => {
    const m = o as T.Mesh;
    if (!m.isMesh) return;
    const key = (m.material as T.Material).name.replace(/^m_/, '').replace(/\.\d+$/, '');
    m.material = kit[key] ?? kit.matte;
    m.userData.key = key;
    const solid = !['glow', 'lava', 'water', 'bifrost', 'beam', 'cloud', 'glass'].includes(key);
    m.castShadow = shadows && solid;
    m.receiveShadow = shadows && (solid || key === 'water');
    if (key === 'bifrost' || key === 'beam' || key === 'glass') m.renderOrder = 3;
    if (key === 'water') m.renderOrder = 2;
  });
}
