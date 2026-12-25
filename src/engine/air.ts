import * as T from 'three';
import type { Theme } from './themes';

/** One sky at a time: everything that has to agree about light and haze reads these. */
export const air = {
  uZen: { value: new T.Color() }, uHor: { value: new T.Color() }, uLow: { value: new T.Color() }, uSpill: { value: new T.Color() },
  uSun: { value: new T.Vector3(0, 1, 0) }, uSunC: { value: new T.Color() }, uHaze: { value: new T.Vector4() },
  uDome: { value: null as T.Texture | null },
  uSurf: { value: null as T.Texture | null },
  uSnow: { value: 0 }, uSnowC: { value: new T.Color() },
};

export function setAir(t: Theme) {
  air.uZen.value.set(t.zenith); air.uHor.value.set(t.horizon); air.uLow.value.set(t.abyss); air.uSpill.value.set(t.spill);
  air.uSun.value.set(...t.sun).normalize(); air.uSunC.value.set(t.sunColor); air.uHaze.value.set(...t.haze);
  air.uSnow.value = t.snow; air.uSnowC.value.set(t.snowColor);
}

export const VN = /* glsl */ `
float h21(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f);
  return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ float v=0.,a=.5; for(int i=0;i<4;i++){ v+=a*vn(p); p=p*2.03+7.1; a*=.5; } return v; }`;

/** The colour of clear air in a direction, and what distance does to a surface. */
export const AIR = /* glsl */ `
uniform vec3 uZen,uHor,uLow,uSpill,uSun,uSunC; uniform vec4 uHaze;
vec3 skyBase(vec3 n){ vec3 c=n.y>0.?mix(uHor,uZen,pow(smoothstep(0.,.62,n.y),.6)):mix(uHor,uLow,smoothstep(0.,-.3,n.y));
  float s=max(dot(n,uSun),0.); return c+uSpill*(pow(s,5.)*.9+pow(s,24.)*.6); }
float hazeAt(vec3 v){ float d=length(v), t=v.y/d*uHaze.z; float g=uHaze.y*exp(clamp(-(cameraPosition.y-uHaze.w)*uHaze.z,-8.,2.));
  float k=abs(t*d)>.001?(1.-exp(clamp(-t*d,-20.,6.)))/t:d; return 1.-exp(-max(0.,d*uHaze.x+g*k)); }
vec3 inAir(vec3 c, vec3 wp){ vec3 v=wp-cameraPosition; vec3 n=normalize(v); n.y=max(n.y*.6,-.12); return mix(c,skyBase(n),hazeAt(v)); }`;

/** Where a direction lands on the painted sky. */
const DOME = /* glsl */ `vec2 domeUv(vec3 n){ n.y=max(n.y,-.08); return n.xz/(1.+n.y)*.44+.5; }`;
export const SKYLOOK = DOME + /* glsl */ `
uniform sampler2D uDome;
vec3 skyLook(vec3 n){ vec3 c=skyBase(n); if(n.y<=0.) return c; vec4 d=texture2D(uDome,domeUv(n)); float k=smoothstep(0.,.05,n.y); return c*(1.-d.a*k)+d.rgb*k; }`;

/** Clouds and northern lights are soft, so they are painted small, on a dome of their own, and looked up from there. */
export class Dome {
  private rt: T.WebGLRenderTarget;
  private scene = new T.Scene();
  private cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  private m: T.ShaderMaterial;
  private n = 0;
  constructor(size: number, private every: number, steps: number, time: T.IUniform<number>) {
    this.rt = new T.WebGLRenderTarget(size, size, { type: T.HalfFloatType, depthBuffer: false });
    air.uDome.value = this.rt.texture;
    const { uDome: _, uSurf: __, ...rest } = air;
    this.m = new T.ShaderMaterial({
      depthTest: false, depthWrite: false, toneMapped: false,
      uniforms: { ...rest, uTime: time, uAur: { value: new T.Vector3() }, uAurA: { value: new T.Color() }, uAurB: { value: new T.Color() }, uCloud: { value: new T.Vector2() } },
      vertexShader: 'varying vec2 u; void main(){ u=uv; gl_Position=vec4(position.xy,0.,1.); }',
      fragmentShader: `varying vec2 u; uniform float uTime; uniform vec3 uAur,uAurA,uAurB; uniform vec2 uCloud; ${VN} ${AIR}
        float ridge(float x){ return smoothstep(.17,.0,abs(x-.5)); }
        float curtain(vec2 p){ float w=vn(p*.6+vec2(uTime*.012,3.)), w2=vn(p*1.7-vec2(uTime*.02,0.)); vec2 q=p+vec2(w*1.9+w2*.35,w*.9);
          float line=ridge(vn(q*vec2(.95,.55)+vec2(0.,uTime*.012))); float rays=.35+.65*vn(vec2(q.x*9.+w*5.,q.y*1.4+uTime*.16)); return line*rays*smoothstep(.22,.62,vn(p*.42+11.)); }
        void main(){ vec2 q=(u-.5)/.44; float r=dot(q,q); vec3 n=vec3(2.*q.x,1.-r,2.*q.y)/(1.+r); if(r>1.25){ gl_FragColor=vec4(0.); return; }
          vec3 col=vec3(0.); float y=max(n.y,.012);
          if(uAur.x>0.){ vec2 dir=normalize(n.xz+1e-4); float side=pow(max(0.,dot(dir,uAur.yz)*.5+.5),2.2); side=mix(side,.55,smoothstep(.55,1.,n.y));
            float jit=h21(gl_FragCoord.xy); vec3 a=vec3(0.);
            for(int i=0;i<${steps};i++){ float t=(float(i)+jit)/float(${steps}); float h=.85+t*1.05; vec2 p=n.xz/(y+.14)*h; float c=curtain(p*.82);
              vec3 tint=mix(uAurA,uAurB,smoothstep(.12,.85,t)); a+=tint*c*exp(-t*2.6)*smoothstep(0.,.05,t+.02); }
            col=a/float(${steps})*uAur.x*side*9.*smoothstep(.015,.16,n.y); col/=1.+max(col.r,max(col.g,col.b))*.75; }   // bright curtains keep their colour
          vec2 cp=n.xz/(y+.16)*.75+vec2(uTime*.004,uTime*.002); float d=fbm(cp*1.3+fbm(cp*2.1)*.7);
          float lo=1.-uCloud.x; float cover=smoothstep(lo*.62+.12,lo*.62+.42,d)*smoothstep(.0,.09,n.y);
          float lit=clamp((d-fbm(cp*1.3+uSun.xz*.22+fbm(cp*2.1)*.7))*3.+.35,0.,1.); vec3 base=skyBase(n);
          vec3 cc=mix(base*.42,base*1.05+(uSunC*.16+uSpill*.5)*uCloud.y,lit*uCloud.y)+col*.18;
          cover*=.86; gl_FragColor=vec4(col*(1.-cover*.82)+cc*cover,cover); }`,
    });
    this.scene.add(new T.Mesh(new T.PlaneGeometry(2, 2), this.m));
  }
  set(t: Theme) {
    const [k, deg, a, b] = t.aurora ?? [0, 0, '#000000', '#000000'], u = this.m.uniforms, w = T.MathUtils.degToRad(deg);
    u.uAur.value.set(k, Math.sin(w), -Math.cos(w)); u.uAurA.value.set(a); u.uAurB.value.set(b); u.uCloud.value.set(...t.clouds);
    this.n = 0;
  }
  paint(r: T.WebGLRenderer) {
    if (this.n++ % this.every) return;
    const was = r.getRenderTarget(), s = r.shadowMap.autoUpdate;
    r.shadowMap.autoUpdate = false;
    r.setRenderTarget(this.rt); r.render(this.scene, this.cam); r.setRenderTarget(was);
    r.shadowMap.autoUpdate = s;
  }
}

export function makeSky(t: Theme, time: T.IUniform<number>): T.Mesh {
  const { uSurf: _, ...rest } = air;
  const m = new T.ShaderMaterial({
    side: T.BackSide, depthWrite: false, fog: false, uniforms: { ...rest, uTime: time, stars: { value: t.stars }, disc: { value: t.disc } },
    vertexShader: 'varying vec3 d; void main(){ d=position; vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position*100.,1.); gl_Position=p.xyww; }',
    fragmentShader: `varying vec3 d; uniform float uTime,stars,disc; ${AIR} ${SKYLOOK}
      float h(vec3 p){ return fract(sin(dot(p,vec3(12.9898,78.233,37.719)))*43758.5453); }
      void main(){ vec3 n=normalize(d); vec3 c=skyLook(n); float s=max(dot(n,uSun),0.), veil=n.y>0.?1.-texture2D(uDome,domeUv(n)).a:0.;
        c+=uSunC*disc*(smoothstep(.99935,.99965,s)*2.2*veil+pow(s,420.)*.35);
        if(stars>0.&&n.y>0.) for(int k=0;k<2;k++){ float g=k==0?130.:230.; vec3 q=n*g, id=floor(q); float r=h(id+float(k)); vec3 f=fract(q)-.5;
          c+=vec3(.75,.93,1.)*stars*step(k==0?.9972:.9955,r)*smoothstep(.42,.0,length(f))*(k==0?1.1:.4)*(.65+.35*sin(uTime*1.7+r*900.))*smoothstep(.02,.35,n.y)*veil; }
        gl_FragColor=vec4(c,1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`,
  });
  const s = new T.Mesh(new T.SphereGeometry(1, 48, 32), m);
  s.frustumCulled = false;
  s.renderOrder = 1;                       // after everything solid: only the pixels nobody covered are painted
  return s;
}

/** The five weathered surfaces from blender/realms/wild.py, cut out of one strip: rock, snow, timber, soil, cloth. */
export async function loadSurfaces(url: string, aniso: number) {
  const im = await createImageBitmap(await (await fetch(url)).blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' });
  const N = im.width, L = Math.round(im.height / N), c = document.createElement('canvas');
  c.width = N; c.height = N * L;
  const g = c.getContext('2d', { willReadFrequently: true })!;
  g.drawImage(im, 0, 0);
  const px = g.getImageData(0, 0, N, N * L).data, out = new Uint8Array(px.length);
  for (let l = 0; l < L; l++) for (let y = 0; y < N; y++) {                    // the file is top down, the strip was written bottom up
    const from = (N * L - 1 - (l * N + y)) * N * 4;
    out.set(px.subarray(from, from + N * 4), (l * N + y) * N * 4);
  }
  const t = new T.DataArrayTexture(out, N, N, L);
  t.format = T.RGBAFormat; t.wrapS = t.wrapT = T.RepeatWrapping;
  t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; t.needsUpdate = true;
  air.uSurf.value = t;
}
