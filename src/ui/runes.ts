/** Latin to Younger Futhark (long-branch). Sixteen runes cover every sound, as they did in the Viking Age. */
const MAP: Record<string, string> = {
  a: 'ᛅ', b: 'ᛒ', c: 'ᚴ', d: 'ᛏ', e: 'ᛁ', f: 'ᚠ', g: 'ᚴ', h: 'ᚼ', i: 'ᛁ', j: 'ᛁ', k: 'ᚴ', l: 'ᛚ', m: 'ᛘ', n: 'ᚾ', o: 'ᚢ',
  p: 'ᛒ', q: 'ᚴ', r: 'ᚱ', s: 'ᛋ', t: 'ᛏ', u: 'ᚢ', v: 'ᚢ', w: 'ᚢ', x: 'ᚴᛋ', y: 'ᚢ', z: 'ᛋ', þ: 'ᚦ', ð: 'ᚦ', R: 'ᛦ',
};
export function toRunes(s: string) {
  return s.replace(/th/gi, 'þ').replace(/[^\p{L}\s]/gu, ' ').trim().split(/\s+/)
    .map((w) => [...w].map((c) => MAP[c] ?? MAP[c.toLowerCase()] ?? '').join('').replace(/(.)\1/gu, '$1')).join('᛫');
}
export const firstRune = (s: string) => [...toRunes(s)][0] ?? 'ᛅ';
