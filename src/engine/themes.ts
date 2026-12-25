import type { RealmId } from '../content';

export type Weather = 'pollen' | 'snow' | 'embers' | 'petals' | 'mist' | 'motes' | 'leaves';

export interface Theme {
  /** Straight up, at the skyline, and below it. Haze takes the same colours, so far things melt into the sky. */
  zenith: string; horizon: string; abyss: string;
  /** Moon or low sun: where it stands, its colour and strength, how large its disc looks, and the light it spills into the haze. */
  sun: [number, number, number]; sunColor: string; sunPower: number; disc: number; spill: string;
  sky: string; ground: string; ambient: number;
  /** Haze per metre, thicker haze near the ground, how fast that thins with height, and the height it lies at. */
  haze: [number, number, number, number];
  stars: number;
  /** Strength, compass bearing (degrees from north, clockwise), colour at the hem and at the top. */
  aurora?: [number, number, string, string];
  /** Cover 0..1 and how much light the clouds catch. */
  clouds: [number, number];
  /** How much snow lies on everything that faces the sky, and its colour. */
  snow: number; snowColor: string;
  peaks: { turn: number; y: number; scale: number; tall: number; rock: string; snow: number };
  /** Open water round the island at this height. */
  sea?: { y: number; deep: string; shoal: string };
  fire: [string, number];
  weather: Weather; weatherColor: string;
  flame: [string, string];
  accent: string;
  /** Tint of shadows and lights, saturation, exposure. */
  grade: { dark: string; light: string; sat: number; exposure: number };
  /** Sound: root note (Hz), wind level, crackle level. */
  tone: [number, number, number];
}

const NIGHT = { dark: '#062a33', light: '#ffeeda', sat: 1.1, exposure: 0.94 };

export const themes: Record<RealmId | 'hub', Theme> = {
  hub: {
    zenith: '#03191f', horizon: '#14586a', abyss: '#062730', sun: [-0.5, 0.55, 0.62], sunColor: '#8fdbe6', sunPower: 2.0, disc: 0, spill: '#0d3c44',
    sky: '#3d98a8', ground: '#12343d', ambient: 1.5, haze: [0.0009, 0.007, 0.1, -20], stars: 1, aurora: [1.7, 6, '#16f0c0', '#0f9ad6'], clouds: [0.42, 0.6],
    snow: 0.75, snowColor: '#8fbccb', peaks: { turn: 200, y: -14, scale: 0.92, tall: 0.62, rock: '#59636a', snow: 1 }, sea: { y: -14, deep: '#04202a', shoal: '#0c3a46' }, fire: ['#ff9a45', 1],
    weather: 'snow', weatherColor: '#cfeef2', flame: ['#ffd27a', '#ff7a2a'], accent: '#e0a24a', grade: NIGHT, tone: [98, 0.5, 0],
  },
  midgard: {
    zenith: '#04212b', horizon: '#1f7687', abyss: '#0a3440', sun: [-0.62, 0.5, 0.42], sunColor: '#8fdbe6', sunPower: 1.9, disc: 0, spill: '#0d424a',
    sky: '#3a96a8', ground: '#103039', ambient: 1.05, haze: [0.0021, 0.008, 0.11, 0], stars: 1, aurora: [2.3, -14, '#16f0c0', '#0f9ad6'], clouds: [0.45, 0.6],
    snow: 1, snowColor: '#8fbccb', peaks: { turn: 0, y: 0, scale: 0.86, tall: 0.62, rock: '#565f66', snow: 1 }, sea: { y: 0, deep: '#04202a', shoal: '#1d5b66' }, fire: ['#ff9640', 1],
    weather: 'snow', weatherColor: '#cfeef2', flame: ['#ffe08a', '#ff7a2a'], accent: '#e0a24a', grade: NIGHT, tone: [110, 0.45, 0.12],
  },
  asgard: {
    zenith: '#122c4c', horizon: '#ab8468', abyss: '#66697c', sun: [-0.72, 0.3, 0.42], sunColor: '#ffc285', sunPower: 3.6, disc: 1, spill: '#96582c',
    sky: '#7f9dc4', ground: '#4a3a34', ambient: 1.35, haze: [0.0016, 0.016, 0.1, -12], stars: 0.5, aurora: [0.5, 20, '#ffcf7a', '#b06ad0'], clouds: [0.55, 1],
    snow: 0, snowColor: '#f1ece6', peaks: { turn: 120, y: -26, scale: 0.95, tall: 0.62, rock: '#6a625e', snow: 1 }, fire: ['#ffa850', 0.9],
    weather: 'motes', weatherColor: '#ffd890', flame: ['#fff0b0', '#ffa53a'], accent: '#e8b050', grade: { dark: '#1a3048', light: '#fff0d6', sat: 1.02, exposure: 1.0 }, tone: [146.8, 0.4, 0.05],
  },
  vanaheim: {
    zenith: '#1f3f52', horizon: '#b3a084', abyss: '#5d5f55', sun: [0.62, 0.26, 0.5], sunColor: '#ffbf78', sunPower: 3.9, disc: 1, spill: '#a8682c',
    sky: '#7f9fb0', ground: '#33352a', ambient: 1.2, haze: [0.003, 0.016, 0.12, -2], stars: 0, clouds: [0.5, 1],
    snow: 0, snowColor: '#e8ecec', peaks: { turn: 60, y: -20, scale: 0.8, tall: 0.62, rock: '#5a5840', snow: 0.25 }, fire: ['#ffa24c', 0.9],
    weather: 'pollen', weatherColor: '#ffe28f', flame: ['#ffe08a', '#ff7a2a'], accent: '#e59a4a', grade: { dark: '#153440', light: '#fff0d8', sat: 0.98, exposure: 1.0 }, tone: [130.8, 0.25, 0.04],
  },
  alfheim: {
    zenith: '#0c1c42', horizon: '#6f7aa8', abyss: '#38446a', sun: [0.5, 0.42, -0.5], sunColor: '#f2c6dc', sunPower: 2.3, disc: 0.6, spill: '#7a4468',
    sky: '#7d9ad0', ground: '#2a3444', ambient: 1.4, haze: [0.0028, 0.014, 0.1, -4], stars: 1, aurora: [0.85, 30, '#7fd8ff', '#c05ad8'], clouds: [0.4, 0.8],
    snow: 0, snowColor: '#efe8f2', peaks: { turn: 260, y: -24, scale: 0.88, tall: 0.62, rock: '#5a5670', snow: 1 }, fire: ['#ffd6a0', 0.8],
    weather: 'petals', weatherColor: '#f0b9d2', flame: ['#fff3c0', '#ffc46a'], accent: '#e08ab4', grade: { dark: '#1c2450', light: '#ffeef4', sat: 1.04, exposure: 1.0 }, tone: [164.8, 0.2, 0],
  },
  jotunheim: {
    zenith: '#1b3349', horizon: '#93aebf', abyss: '#4d6677', sun: [0.66, 0.34, 0.42], sunColor: '#ffdcb6', sunPower: 3.0, disc: 0.8, spill: '#6a5a50',
    sky: '#7fa3bf', ground: '#37424c', ambient: 1.4, haze: [0.0046, 0.018, 0.09, 0], stars: 0, clouds: [0.75, 1],
    snow: 1, snowColor: '#e3edf3', peaks: { turn: 310, y: -12, scale: 0.82, tall: 0.62, rock: '#5b626b', snow: 1 }, fire: ['#ff9a48', 0.9],
    weather: 'snow', weatherColor: '#f2f8fb', flame: ['#ffe08a', '#ff7a2a'], accent: '#7fb0d0', grade: { dark: '#16323f', light: '#fff2e2', sat: 0.94, exposure: 1.0 }, tone: [73.4, 0.6, 0],
  },
  svartalfheim: {
    zenith: '#05060f', horizon: '#2c2440', abyss: '#0e0b1a', sun: [-0.45, 0.8, 0.4], sunColor: '#9fa6e0', sunPower: 1.3, disc: 0, spill: '#1a1228',
    sky: '#6f6590', ground: '#4a2f22', ambient: 1.5, haze: [0.005, 0.02, 0.09, -8], stars: 1, clouds: [0.35, 0.3],
    snow: 0, snowColor: '#c8c4d8', peaks: { turn: 170, y: -8, scale: 0.7, tall: 0.62, rock: '#3a3440', snow: 0.1 }, fire: ['#ff8a3a', 1.2],
    weather: 'embers', weatherColor: '#ff9a4a', flame: ['#ffd27a', '#ff6a1a'], accent: '#e58a3c', grade: { dark: '#1a1a38', light: '#ffe6c8', sat: 1.02, exposure: 1.08 }, tone: [82.4, 0.12, 0.6],
  },
  niflheim: {
    zenith: '#0b3144', horizon: '#6ba2b4', abyss: '#2f6478', sun: [0.7, 0.42, -0.25], sunColor: '#d3f1fa', sunPower: 2.2, disc: 0.3, spill: '#2f5f6c',
    sky: '#74b0c6', ground: '#24485a', ambient: 1.5, haze: [0.0105, 0.028, 0.08, 0], stars: 0.4, aurora: [1.1, 0, '#4ff0d0', '#5a7af0'], clouds: [0.6, 0.8],
    snow: 1, snowColor: '#e2f0f6', peaks: { turn: 40, y: -10, scale: 0.74, tall: 0.62, rock: '#4c6070', snow: 1 }, fire: ['#7fe0ff', 0.9],
    weather: 'snow', weatherColor: '#eefafd', flame: ['#e0fbff', '#4fc4f0'], accent: '#6fcbe8', grade: { dark: '#0f3f50', light: '#f2fbff', sat: 0.98, exposure: 1.0 }, tone: [123.5, 0.9, 0],
  },
  muspelheim: {
    zenith: '#0a080c', horizon: '#5a2a1c', abyss: '#4a1a0c', sun: [-0.45, 0.4, 0.5], sunColor: '#ff9a62', sunPower: 1.9, disc: 0.3, spill: '#7a2a0c',
    sky: '#7a7480', ground: '#6a2a14', ambient: 1.35, haze: [0.0036, 0.013, 0.09, -8], stars: 0, clouds: [0.8, 0.5],
    snow: 0, snowColor: '#5a5048', peaks: { turn: 90, y: -16, scale: 0.8, tall: 0.62, rock: '#2a2222', snow: 0 }, fire: ['#ff7a2a', 1.3],
    weather: 'embers', weatherColor: '#ff8a3a', flame: ['#ffe08a', '#ff5a1a'], accent: '#ff7a3a', grade: { dark: '#1c1a24', light: '#ffe8d0', sat: 0.96, exposure: 1.4 }, tone: [65.4, 0.3, 1],
  },
  helheim: {
    zenith: '#091518', horizon: '#4d6a68', abyss: '#20342f', sun: [-0.6, 0.45, -0.25], sunColor: '#c0e8d8', sunPower: 1.6, disc: 0.2, spill: '#1d3f34',
    sky: '#5f8c80', ground: '#1f2f2c', ambient: 1.45, haze: [0.0115, 0.034, 0.1, 0], stars: 0.2, aurora: [0.55, 10, '#3fe0a0', '#2f7a8a'], clouds: [0.7, 0.5],
    snow: 0.35, snowColor: '#b9cdc4', peaks: { turn: 220, y: -8, scale: 0.7, tall: 0.62, rock: '#3f4a48', snow: 0.5 }, fire: ['#5fe8b4', 0.9],
    weather: 'mist', weatherColor: '#7fa598', flame: ['#dffff0', '#3fd9a0'], accent: '#6fd0a8', grade: { dark: '#10302c', light: '#eefff6', sat: 0.94, exposure: 1.05 }, tone: [77.8, 0.7, 0],
  },
};
