import * as T from 'three';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import type { Theme } from './themes';

/** The last touch: film curve, cool shadows against warm lights, darker corners, a little grain. */
export class Grade extends ShaderPass {
  constructor() {
    super(new T.ShaderMaterial({
      name: 'grade', depthTest: false, depthWrite: false, toneMapped: false,
      uniforms: { tDiffuse: { value: null }, uDark: { value: new T.Color() }, uLight: { value: new T.Color() }, uSat: { value: 1 }, uExp: { value: 1 }, uTime: { value: 0 }, uAspect: { value: 1 } },
      vertexShader: 'varying vec2 u; void main(){ u=uv; gl_Position=vec4(position.xy,0.,1.); }',
      fragmentShader: `varying vec2 u; uniform sampler2D tDiffuse; uniform vec3 uDark,uLight; uniform float uSat,uExp,uTime,uAspect;
        vec3 film(vec3 c){ const mat3 A=mat3(.59719,.07600,.02840,.35458,.90834,.13383,.04823,.01566,.83777), B=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602);
          c=A*c; c=(c*(c+.0245786)-.000090537)/(c*(.983729*c+.4329510)+.238081); return clamp(B*c,0.,1.); }
        void main(){ vec3 c=max(texture2D(tDiffuse,u).rgb,0.)*uExp/.6; vec2 q=(u-.5)*vec2(min(uAspect,1.6)/1.25,1.); c*=1.-smoothstep(.35,1.05,length(q))*.5; c=film(c);
          float l=dot(c,vec3(.2126,.7152,.0722)); c=mix(vec3(l),c,uSat); c+=uDark*.11*(1.-smoothstep(0.,.35,l)); c*=mix(vec3(1.),uLight,smoothstep(.3,.95,l));
          c=mix(c*12.92,1.055*pow(max(c,0.),vec3(1./2.4))-.055,step(.0031308,c));
          c+=(fract(52.9829189*fract(dot(gl_FragCoord.xy+floor(uTime*24.)*5.588,vec2(.06711056,.00583715))))-.5)*.016; gl_FragColor=vec4(c,1.); }`,
    }));
  }
  set(t: Theme) { const u = this.uniforms; u.uDark.value.set(t.grade.dark); u.uLight.value.set(t.grade.light); u.uSat.value = t.grade.sat; u.uExp.value = t.grade.exposure; }
}
