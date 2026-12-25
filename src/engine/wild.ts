import * as T from 'three';
import { Reflector } from 'three/addons/objects/Reflector.js';
import { AIR, SKYLOOK, VN, air } from './air';
import { clock, NEAR, patch, type Bed } from './materials';
import type { Theme } from './themes';

export interface WildAssets { peaks: T.Mesh; peaksMap: T.Texture; fir: T.Texture; leaf: T.Texture }
/** Layer for whatever the water need not mirror. */
export const NO_MIRROR = 1;
const SPAN = 520;

/** The mountains on the skyline: one ring for every realm, turned, sunk and coloured to suit. */
export function makePeaks(A: WildAssets, t: Theme): T.Mesh {
  const p = t.peaks, m = new T.Mesh(A.peaks.geometry, patch(new T.MeshLambertMaterial(), 'peaks', {
    fragPars: 'uniform sampler2D uMap; uniform vec4 uTurn; uniform vec3 uRock; uniform float uCap;',
    surf: `{ vec2 q=mat2(uTurn.x,uTurn.y,-uTurn.y,uTurn.x)*vWp.xz/uTurn.z; vec3 a=texture2D(uMap,vec2(q.x,-q.y)/${SPAN * 2}.+.5).rgb; vec2 s=a.xy*2.-1.; vec3 on=vec3(s.x,sqrt(max(.02,1.-dot(s,s))),-s.y);
      vec3 wn=vec3(uTurn.x*on.x+uTurn.y*on.z,on.y,uTurn.x*on.z-uTurn.y*on.x); wn.y=max(wn.y,.02); vec4 r=tri(0.,vWp*.022,wn,.9), r2=tri(0.,vWp*.09+.3,r.xyz,.5); float hh=mix(r.w,r2.w,.4);
      float cap=uCap*smoothstep(.52,.72,wn.y+(hh-.5)*.34+(vn(vWp.xz*.03)-.5)*.2+clamp(vWp.y*.0016,0.,.12)); vec3 rock=uRock*(.35+1.15*hh)*(.5+.75*a.b);
      diffuseColor.rgb=mix(rock,uSnowC*(.62+.4*a.b),cap); wn=mix(r2.xyz,normalize(wn+(r.xyz-wn)*.25),cap); normal=normalize((viewMatrix*vec4(wn,0.)).xyz); }`,
  }, { uMap: { value: A.peaksMap }, uTurn: { value: new T.Vector4(Math.cos(T.MathUtils.degToRad(p.turn)), Math.sin(T.MathUtils.degToRad(p.turn)), p.scale, 0) }, uRock: { value: new T.Color(p.rock) }, uCap: { value: p.snow } }));
  m.applyMatrix4(A.peaks.matrixWorld);
  m.applyMatrix4(new T.Matrix4().makeScale(p.scale, p.scale * p.tall, p.scale));
  m.applyMatrix4(new T.Matrix4().makeRotationY(T.MathUtils.degToRad(p.turn)));
  m.position.y += p.y;
  m.userData.shared = true;
  m.frustumCulled = false;
  return m;
}

/** Cards of needles round a stem; one unit tall. */
function firGeometry(seed: number, boughs: number) {
  let s = seed; const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  const P: number[] = [], N: number[] = [], U: number[] = [], I: number[] = [];
  const quad = (a: T.Vector3[], n: T.Vector3[], uv: number[][]) => { const o = P.length / 3; a.forEach((v, i) => { P.push(v.x, v.y, v.z); N.push(n[i].x, n[i].y, n[i].z); U.push(...uv[i]); }); I.push(o, o + 1, o + 2, o, o + 2, o + 3); };
  for (let i = 0; i < 7; i++) {                                        // the stem reads from the woody left edge of the twig picture
    const a = (i / 7) * Math.PI * 2, b = ((i + 1) / 7) * Math.PI * 2, v = (q: number, r: number, y: number) => new T.Vector3(Math.cos(q) * r, y, Math.sin(q) * r);
    quad([v(a, 0.021, -0.03), v(b, 0.021, -0.03), v(b, 0.004, 0.93), v(a, 0.004, 0.93)], [v(a, 1, 0), v(b, 1, 0), v(b, 1, 0), v(a, 1, 0)], [[0.008, 0.495], [0.008, 0.505], [0.012, 0.505], [0.012, 0.495]]);
  }
  for (let i = 0; i < boughs; i++) {
    const t = ((i + rnd() * 0.8) / boughs) ** 0.86, y = 0.1 + t * 0.87, L = (0.265 * (1 - t) ** 0.82 + 0.018) * (0.78 + rnd() * 0.4), a = i * 2.39996 + rnd() * 0.5;
    const out = new T.Vector3(Math.cos(a), 0, Math.sin(a)), side = new T.Vector3(-out.z, 0, out.x), droop = 0.16 + 0.42 * (1 - t) + rnd() * 0.12;
    const p0 = new T.Vector3(0, y, 0), p1 = p0.clone().addScaledVector(out, L * 0.55).add(new T.Vector3(0, -droop * L * 0.5, 0)), p2 = p0.clone().addScaledVector(out, L).add(new T.Vector3(0, -droop * L * 0.78, 0));
    for (const roll of [0.5, -0.5]) {
      const w = L * 0.36, sd = side.clone().multiplyScalar(Math.cos(roll)).add(new T.Vector3(0, Math.sin(roll), 0)).multiplyScalar(w);
      const nn = (q: T.Vector3, k: number) => new T.Vector3(out.x * 0.55, 0.75, out.z * 0.55).addScaledVector(side, k * 0.35).addScaledVector(q, 0).normalize();
      for (const [q0, q1, u0, u1] of [[p0, p1, 0, 0.55], [p1, p2, 0.55, 1]] as [T.Vector3, T.Vector3, number, number][])
        quad([q0.clone().sub(sd), q1.clone().sub(sd), q1.clone().add(sd), q0.clone().add(sd)], [nn(q0, -1), nn(q1, -1), nn(q1, 1), nn(q0, 1)], [[u0, 0], [u1, 0], [u1, 1], [u0, 1]]);
    }
  }
  return pack(P, N, U, I);
}
/** A mass of leafy twigs on an unseen ball of radius one. */
function crownGeometry(seed: number, n: number) {
  let s = seed; const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  const P: number[] = [], N: number[] = [], U: number[] = [], I: number[] = [];
  for (let i = 0; i < n; i++) {
    const y = 1 - (2 * (i + 0.5)) / n, r = Math.sqrt(1 - y * y), a = i * 2.39996, d = new T.Vector3(Math.cos(a) * r, y, Math.sin(a) * r), c = d.clone().multiplyScalar(0.62 + rnd() * 0.3);
    const f = d.clone().add(new T.Vector3(rnd() - 0.5, rnd() - 0.5, rnd() - 0.5).multiplyScalar(1.5)).normalize(), x = new T.Vector3(0, 1, 0).cross(f).normalize(), z = f.clone().cross(x), q = rnd() * 6.28, k = 0.52 + rnd() * 0.22;
    const ux = x.clone().multiplyScalar(Math.cos(q) * k).addScaledVector(z, Math.sin(q) * k), uy = x.clone().multiplyScalar(-Math.sin(q) * k).addScaledVector(z, Math.cos(q) * k), o = P.length / 3;
    for (const [e, g] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const v = c.clone().addScaledVector(ux, e).addScaledVector(uy, g), nn = v.clone().normalize().lerp(d, 0.4).normalize(); P.push(v.x, v.y, v.z); N.push(nn.x, nn.y, nn.z); U.push(e / 2 + 0.5, g / 2 + 0.5); }
    I.push(o, o + 1, o + 2, o, o + 2, o + 3);
  }
  return pack(P, N, U, I);
}
function pack(P: number[], N: number[], U: number[], I: number[]) {
  const g = new T.BufferGeometry();
  g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(U, 2)); g.setIndex(I);
  return g;
}

const SWAY = (k: string) => `{ vec3 b=vec3(instanceMatrix[3]); float big=length(instanceMatrix[1].xyz); float w=${k}; transformed.xz+=vec2(.03,.02)*w*(sin(uTime*1.1+b.x*.3+b.z*.2)+.4*sin(uTime*2.9+wp.x*1.3+wp.y))/max(big,1.)*2.; }`;

function foliage(map: T.Texture, key: string, sway: string, cling: string) {
  const m = patch(new T.MeshStandardMaterial({ map, alphaTest: 0.42, side: T.DoubleSide, roughness: 0.9 }), key, {
    vert: SWAY(sway), color: NEAR,
    surf: `{ normal=normalize(vNormal); vec3 wn=normalize(inverseTransformDirection(normal,viewMatrix)); float back=gl_FrontFacing?1.:.82; diffuseColor.rgb*=back*(.7+.6*vn(vWp.xz*.8+vWp.y*1.1));
      float lie=wn.y*.55+(vn(vWp.xz*3.1+vWp.y*5.)-.5)*1.15+(vn(vWp.xz*.6+vWp.y*.5)-.5)*.5; float sn=smoothstep(.34,.6,lie+${cling})*uSnow; diffuseColor.rgb=mix(diffuseColor.rgb,uSnowC*.92,sn); roughnessFactor=mix(.9,.6,sn); }`,
  });
  return m;
}
function depth(map: T.Texture) { return new T.MeshDepthMaterial({ depthPacking: T.RGBADepthPacking, map, alphaTest: 0.42, side: T.DoubleSide }); }

export function makeFirs(list: (number | string)[][], A: WildAssets, low: boolean): T.InstancedMesh[] {
  if (!list.length) return [];
  const mat = foliage(A.fir, 'firs', 'position.y*position.y*big*.32', '.02'), dm = depth(A.fir), mt = new T.Matrix4(), q = new T.Quaternion(), e = new T.Euler();
  return [11, 97, 541].flatMap((seed, k): T.InstancedMesh[] => {
    const mine = list.filter((_, i) => i % 3 === k);
    if (!mine.length) return [];
    const im = new T.InstancedMesh(firGeometry(seed, low ? 62 : 118), mat, mine.length);
    mine.forEach((f, i) => {
      const [x, y, z, h, r, c] = f as [number, number, number, number, number, string], w = 0.88 + ((i * 37) % 10) * 0.03;
      im.setMatrixAt(i, mt.compose(new T.Vector3(x, y, z), q.setFromEuler(e.set(Math.sin(i * 7.1) * 0.03, r, Math.cos(i * 3.7) * 0.03)), new T.Vector3(h * w, h, h * w)));
      im.setColorAt(i, new T.Color(c).multiplyScalar(1.5 + ((i * 13) % 7) * 0.05));
    });
    im.customDepthMaterial = dm; im.castShadow = im.receiveShadow = true;
    return [im];
  });
}

export function makeCrowns(list: (number | string)[][], A: WildAssets, low: boolean, scale = 1): T.InstancedMesh[] {
  if (!list.length) return [];
  const mat = foliage(A.leaf, 'crowns', 'big*.35', '-.12'), mt = new T.Matrix4(), q = new T.Quaternion(), e = new T.Euler();
  const im = new T.InstancedMesh(crownGeometry(5, low ? 20 : 40), mat, list.length);
  list.forEach((f, i) => {
    const [x, y, z, r, sq, c] = f as [number, number, number, number, number, string], k = r * 1.16 * scale;
    im.setMatrixAt(i, mt.compose(new T.Vector3(x, y, z), q.setFromEuler(e.set(0, i * 2.1, 0)), new T.Vector3(k, k * Math.max(0.72, sq), k)));
    im.setColorAt(i, new T.Color(c).multiplyScalar(1.12));
  });
  im.customDepthMaterial = depth(A.leaf); im.castShadow = im.receiveShadow = true;
  return [im];
}

/** Open water that mirrors the shore, the fires on it and the sky. */
export function makeSea(t: Theme, bed: Bed | null, low: boolean, size: number): T.Mesh {
  if (!bed) { const map = new T.DataTexture(new Float32Array([-99]), 1, 1, T.RedFormat, T.FloatType); map.needsUpdate = true; bed = { map, size: 1 }; }
  const s = t.sea!, uniforms = { ...clock, ...air, tDiffuse: { value: null }, textureMatrix: { value: new T.Matrix4() }, color: { value: new T.Color() }, uBed: { value: bed.map }, uBedSize: { value: bed.size }, uDeep: { value: new T.Color(s.deep) }, uShoal: { value: new T.Color(s.shoal) } };
  const vertexShader = 'uniform mat4 textureMatrix; varying vec4 vU; varying vec3 vWp; void main(){ vec4 w=modelMatrix*vec4(position,1.); vWp=w.xyz; vU=textureMatrix*vec4(position,1.); gl_Position=projectionMatrix*viewMatrix*w; }';
  const fragmentShader = `precision highp sampler2DArray; varying vec4 vU; varying vec3 vWp; uniform sampler2D tDiffuse,uBed; uniform highp sampler2DArray uSurf; uniform float uTime,uBedSize; uniform vec3 uDeep,uShoal; ${VN} ${AIR} ${SKYLOOK}
    void main(){ vec3 v=vWp-cameraPosition; float d=length(v); vec3 vd=v/d; vec2 b=vWp.xz/uBedSize+.5; float inside=step(max(abs(b.x-.5),abs(b.y-.5)),.495); float depth=mix(9.,vWp.y-texture2D(uBed,b).r,inside);
      vec2 q=vWp.xz; vec2 a=(texture(uSurf,vec3(q*.05+uTime*vec2(.008,.005),1.)).xy+texture(uSurf,vec3(q*.13-uTime*vec2(.01,.014),1.)).xy-1.)*.55+(texture(uSurf,vec3(q*.41+uTime*vec2(-.02,.03),1.)).xy-.5)*.5*smoothstep(60.,8.,d);
      float calm=mix(1.,.35,smoothstep(20.,160.,d)); vec3 n=normalize(vec3(a.x*.42*calm,1.,a.y*.42*calm)); float fr=.025+.975*pow(1.-max(dot(-vd,n),0.),5.); fr=mix(fr,.85,.12);
      ${low ? 'vec3 rd=reflect(vd,n); rd.y=abs(rd.y); vec3 re=skyLook(rd);'
      : `vec2 uv=vU.xy/vU.w; vec2 o=n.xz*vec2(.055,.16)*(1.+6./max(d,3.)); vec3 re=vec3(0.); for(int i=0;i<5;i++){ float k=float(i)-2.; re+=texture2D(tDiffuse,clamp(uv+o*(1.+k*.35)+vec2(0.,k*.007),.001,.999)).rgb*(1.-abs(k)*.28); } re/=3.32;`}
      float rip=fbm(q*.9+vec2(uTime*.09,-uTime*.12)), fine=vn(q*3.4+vec2(-uTime*.35,uTime*.28)); vec3 lightUp=uHor*.5+uSunC*.1;
      vec3 body=mix(uShoal,uDeep,smoothstep(.1,2.4,depth))*(lightUp+.35); vec3 c=mix(body,re,fr);
      vec3 hv=normalize(uSun-vd); c+=uSunC*pow(max(dot(n,hv),0.),420.)*1.6;
      float edge=depth+(rip-.5)*.34+(fine-.5)*.1, wave=fract(depth*1.3-uTime*.13+rip*.5); float foam=max(smoothstep(.16,.03,edge),smoothstep(.9,.98,wave)*smoothstep(1.,.25,depth)*smoothstep(.4,.62,fine)*.5);
      c=mix(c,(uHor*.7+uSunC*.28)*vec3(.9,.97,1.),foam*.6); c=inAir(c,vWp); gl_FragColor=vec4(c,smoothstep(-.02,.3,depth)*.75+.25*max(foam,smoothstep(.0,.5,depth)));
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`;
  const geo = new T.RingGeometry(0.01, 460, 64, 6);
  let m: T.Mesh;
  if (low) m = new T.Mesh(geo, new T.ShaderMaterial({ uniforms, vertexShader, fragmentShader }));
  else {
    const R = new Reflector(geo, { textureWidth: size, textureHeight: size, multisample: 0, shader: { name: 'sea', uniforms, vertexShader, fragmentShader } });
    const mt = R.material as T.ShaderMaterial;                        // Reflector copies uniforms; ours must stay the shared ones
    for (const k of Object.keys(uniforms) as (keyof typeof uniforms)[]) if (!['tDiffuse', 'textureMatrix', 'color'].includes(k)) mt.uniforms[k] = uniforms[k];
    m = R;
  }
  (m.material as T.ShaderMaterial).transparent = true;
  m.rotation.x = -Math.PI / 2; m.position.y = s.y; m.renderOrder = 2; m.frustumCulled = false;
  return m;
}

/** Real light for the fires nearest the hero; the rest have to make do with their glow. */
export class Fires {
  group = new T.Group();
  private pool: { l: T.PointLight; at: number; k: number }[] = [];
  constructor(private list: number[][], theme: Theme, n: number) {
    const cold = new T.Color(theme.fire[0]).b > new T.Color(theme.fire[0]).r;
    this.tint = list.map((f) => new T.Color(cold && f[4] ? '#ff9640' : theme.fire[0]));
    this.power = theme.fire[1];
    for (let i = 0; i < n; i++) { const l = new T.PointLight('#ff9640', 0, 13, 1.8); this.pool.push({ l, at: -1, k: 0 }); this.group.add(l); }
  }
  private tint: T.Color[];
  private power: number;
  update(dt: number, t: number, at: T.Vector3) {
    const near = this.list.map((f, i) => [Math.hypot(f[0] - at.x, (f[1] - at.y) * 1.5, f[2] - at.z), i]).sort((a, b) => a[0] - b[0]).slice(0, this.pool.length).filter((q) => q[0] < 46).map((q) => q[1]);
    const free = near.filter((i) => !this.pool.some((p) => p.at === i));
    for (const p of this.pool) {
      const on = near.includes(p.at);
      p.k = T.MathUtils.damp(p.k, on ? 1 : 0, on ? 3 : 7, dt);
      if (!on && p.k < 0.03) { p.at = free.shift() ?? -1; p.k = 0; if (p.at >= 0) { const f = this.list[p.at]; p.l.position.set(f[0], f[1] + 0.45 * f[3], f[2]); p.l.color.copy(this.tint[p.at]); } }
      const s = p.at < 0 ? 0 : this.list[p.at][3];
      p.l.intensity = p.k * this.power * 8.5 * Math.min(1.8, 0.3 + s) * (0.86 + 0.1 * Math.sin(t * 9 + p.at * 3) + 0.07 * Math.sin(t * 23.7 + p.at));
    }
  }
}
