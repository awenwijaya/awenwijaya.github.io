// Compress Blender's raw GLBs (quantize + meshopt) and pictures into public/world.
import { NodeIO, Logger, PropertyType } from '@gltf-transform/core';
import { EXTMeshoptCompression, KHRMeshQuantization } from '@gltf-transform/extensions';
import { dedup, weld, quantize, reorder, prune } from '@gltf-transform/functions';
import { MeshoptEncoder } from 'meshoptimizer';
import { mkdirSync, readdirSync, statSync, existsSync } from 'node:fs';
import sharp from 'sharp';

await MeshoptEncoder.ready;
// Never dedup materials: ours differ only by name, and the name decides which shader they get.
const same = () => dedup({ propertyTypes: [PropertyType.ACCESSOR] });
const io = new NodeIO().registerExtensions([EXTMeshoptCompression, KHRMeshQuantization]).registerDependencies({ 'meshopt.encoder': MeshoptEncoder });
io.setLogger(new Logger(Logger.Verbosity.ERROR));
const kb = (p) => Math.round(statSync(p).size / 1024) + ' KB';

// How sharp an edge must be to stay an edge, per kind of surface. Everything flatter is shaded as one curved piece.
const CREASE = { ground: 180, stone: 58, wood: 38, thatch: 30, matte: 50, leaf: 60, folk: 62, raven: 70, messenger: 60, gold: 40, fir: 60, crown: 80, shade: 80, peaks: 180, ice: 14, glass: 30, cloud: 180, grass: 60, water: 180 };

/** Blender hands over flat faces. Give every corner a normal shared with its smooth neighbours, and blend their colours too. */
function smooth(doc) {
  for (const mesh of doc.getRoot().listMeshes()) for (const prim of mesh.listPrimitives()) {
    const kind = (prim.getMaterial()?.getName() ?? '').replace(/^m_/, '').replace(/\.\d+$/, '');
    const deg = CREASE[kind];
    if (deg === undefined) continue;
    const P = prim.getAttribute('POSITION').getArray(), I = prim.getIndices()?.getArray() ?? Uint32Array.from({ length: P.length / 3 }, (_, i) => i);
    const n = I.length, cos = Math.cos((deg * Math.PI) / 180), F = new Float32Array(n);      // per corner: the face normal, area-weighted
    const U = new Float32Array(n);
    for (let t = 0; t < n; t += 3) {
      const [a, b, c] = [I[t] * 3, I[t + 1] * 3, I[t + 2] * 3];
      const ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2], vx = P[c] - P[a], vy = P[c + 1] - P[a + 1], vz = P[c + 2] - P[a + 2];
      F[t] = uy * vz - uz * vy; F[t + 1] = uz * vx - ux * vz; F[t + 2] = ux * vy - uy * vx;
      U[t] = 1 / (Math.hypot(F[t], F[t + 1], F[t + 2]) || 1e-12);
    }
    const at = new Map();
    for (let i = 0; i < n; i++) {
      const p = I[i] * 3, key = `${Math.round(P[p] * 2000)},${Math.round(P[p + 1] * 2000)},${Math.round(P[p + 2] * 2000)}`;
      const g = at.get(key); g ? g.push(i) : at.set(key, [i]);
    }
    const col = prim.getAttribute('COLOR_0'), ce = col?.getElementSize() ?? 0, C = [];
    if (col) for (let i = 0, q = []; i < n; i++) { col.getElement(I[i], q); for (let k = 0; k < ce; k++) C.push(q[k]); }
    const N = new Float32Array(n * 3), D = new Float32Array(n * ce);
    for (const g of at.values()) for (const i of g) {
      const f = i - (i % 3);
      let x = 0, y = 0, z = 0, w = 0; const s = new Array(ce).fill(0);
      for (const j of g) {
        const h = j - (j % 3), d = (F[f] * F[h] + F[f + 1] * F[h + 1] + F[f + 2] * F[h + 2]) * U[f] * U[h];
        if (j !== i && d < cos) continue;
        x += F[h]; y += F[h + 1]; z += F[h + 2];
        if (!ce) continue;
        let off = 0, top = 0.02;
        for (let k = 0; k < 3; k++) { off += Math.abs(C[i * ce + k] - C[j * ce + k]); top = Math.max(top, C[i * ce + k], C[j * ce + k]); }
        if (off > top * 0.8) continue;                                                         // a painted border stays crisp
        w++; for (let k = 0; k < ce; k++) s[k] += C[j * ce + k];
      }
      const l = Math.hypot(x, y, z) || 1;
      N[i * 3] = x / l; N[i * 3 + 1] = y / l; N[i * 3 + 2] = z / l;
      for (let k = 0; k < ce; k++) D[i * ce + k] = s[k] / w;
    }
    const buf = doc.getRoot().listBuffers()[0];
    for (const name of prim.listSemantics()) {
      const a = prim.getAttribute(name), e = a.getElementSize(), src = a.getArray(), out = name === 'COLOR_0' ? D : new src.constructor(n * e);
      if (name !== 'COLOR_0') for (let i = 0; i < n; i++) for (let k = 0; k < e; k++) out[i * e + k] = name === 'TEXCOORD_0' ? Math.min(1, Math.max(0, (src[I[i] * e + k] + 12) / 32)) : src[I[i] * e + k];
      const b = doc.createAccessor().setType(a.getType()).setArray(out).setBuffer(buf);
      if (name !== 'COLOR_0') b.setNormalized(a.getNormalized());
      prim.setAttribute(name, b);
    }
    prim.setAttribute('NORMAL', doc.createAccessor().setType('VEC3').setArray(N).setBuffer(buf));
    prim.setIndices(doc.createAccessor().setType('SCALAR').setArray(Uint32Array.from({ length: n }, (_, i) => i)).setBuffer(buf));
  }
}

async function pack(src, dst, bits) {
  const doc = await io.read(src);
  doc.setLogger(new Logger(Logger.Verbosity.ERROR));
  smooth(doc);
  // The raven's joints live in its node transforms, which quantizing positions would rewrite.
  if (src.includes('raven')) {
    await doc.transform(same(), prune({ keepAttributes: true }), weld());
    await io.write(dst, doc);
    return console.log(dst, kb(dst), '(joints kept)');
  }
  // Skinned: same reason, but everything except positions can still shrink.
  if (src.includes('/folk/')) {
    await doc.transform(same(), prune({ keepAttributes: true }), weld(), quantize({ pattern: /^(NORMAL|COLOR|JOINTS|WEIGHTS)(_\d+)?$/, quantizeNormal: 8, quantizeColor: 8, quantizeWeight: 8 }), reorder({ encoder: MeshoptEncoder, target: 'size' }));
    doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
    await io.write(dst, doc);
    return console.log(dst, kb(src), '->', kb(dst));
  }
  await doc.transform(
    same(), prune({ keepAttributes: true }), weld(),
    quantize({ quantizePosition: bits, quantizeColor: 10, quantizeNormal: 8, quantizeTexcoord: 14 }),
    reorder({ encoder: MeshoptEncoder, target: 'size' }),
  );
  doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
  await io.write(dst, doc);
  console.log(dst, kb(src), '->', kb(dst));
}

mkdirSync('public/world/mini', { recursive: true });
mkdirSync('public/world/folk', { recursive: true });
mkdirSync('public/world/tex', { recursive: true });
if (existsSync('blender/out/tex')) for (const f of readdirSync('blender/out/tex').filter((f) => f.endsWith('.png'))) {
  const dst = `public/world/tex/${f.replace('.png', '.webp')}`, twig = /^(fir|leaf)/.test(f);
  let im = sharp(`blender/out/tex/${f}`, { limitInputPixels: false });
  if (twig) {                                                       // bleed the colour outwards so the cut-out edge has no halo
    const { data, info } = await im.ensureAlpha().raw().toBuffer({ resolveWithObject: true }), { width: w, height: h } = info;
    for (let pass = 0; pass < 24; pass++) {
      const was = Buffer.from(data);
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
        const i = (y * w + x) * 4;
        if (was[i] + was[i + 1] + was[i + 2] > 6) continue;
        let r = 0, g = 0, b = 0, k = 0;
        for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const j = (((y + dy + h) % h) * w + ((x + dx + w) % w)) * 4; if (was[j] + was[j + 1] + was[j + 2] > 6) { r += was[j]; g += was[j + 1]; b += was[j + 2]; k++; } }
        if (k) { data[i] = r / k; data[i + 1] = g / k; data[i + 2] = b / k; }
      }
    }
    im = sharp(data, { raw: { width: w, height: h, channels: 4 } });
  } else im = im.removeAlpha();
  await im.webp(twig ? { quality: 82, alphaQuality: 90, exact: true } : { quality: 88 }).toFile(dst);
  console.log(dst, kb(dst));
}
if (existsSync('blender/out/folk')) for (const f of readdirSync('blender/out/folk')) await pack(`blender/out/folk/${f}`, `public/world/folk/${f}`);
for (const f of readdirSync('blender/out').filter((f) => f.endsWith('.glb'))) await pack(`blender/out/${f}`, `public/world/${f}`, 14);
if (existsSync('blender/out/mini')) for (const f of readdirSync('blender/out/mini')) await pack(`blender/out/mini/${f}`, `public/world/mini/${f}`, 12);
