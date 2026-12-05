import type { Analysis, Camera, Scan } from './types';

export const CAMERAS: Camera[] = [
  { key: 'top', label: 'Camera 1 — Top View', short: 'Top' },
  { key: 'left', label: 'Camera 2 — Left View', short: 'Left' },
  { key: 'right', label: 'Camera 3 — Right View', short: 'Right' },
  { key: 'bottom_a', label: 'Camera 4 — Bottom View A', short: 'Bottom A' },
  { key: 'bottom_b', label: 'Camera 5 — Bottom View B', short: 'Bottom B' },
];

/** SIMULATED: stands in for a GigE camera frame until hardware is integrated. */
export function placeholder(label: string): string {
  const svg = `<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 320 200'><rect width='320' height='200' fill='#eef3fa'/>
  <path d='M0 150H320M0 50H320M80 0V200M240 0V200' stroke='#dce6f3' stroke-width='1'/>
  <path d='M70 120c20-4 35-30 60-30 20 0 22 14 50 16 30 2 70 6 70 20 0 8-10 10-30 10H80c-14 0-20-6-10-16z' fill='none' stroke='#82aadf' stroke-opacity='.7' stroke-width='2'/>
  <text x='160' y='26' fill='#7891b1' font-family='sans-serif' font-size='13' text-anchor='middle'>${label}</text>
  <text x='160' y='184' fill='#a7b8cb' font-family='sans-serif' font-size='11' text-anchor='middle'>SIMULATED PLACEHOLDER</text></svg>`;
  return `data:image/svg+xml;utf8,${encodeURIComponent(svg)}`;
}

const BRANDS = ['Nike', 'Adidas', 'New Balance', 'Puma', 'Skechers', 'Reebok', 'Converse'];
const MODELS = ['Runner V2', 'Court Classic', 'Trail 410', 'Street Low', 'Pace Elite', 'Canvas Hi'];
const COLORS = ['Black', 'White', 'Grey', 'Navy', 'Red', 'Tan'];
const CONDS = ['Good', 'Fair', 'Poor', 'Damaged'];
const WEAR = ['Light', 'Moderate', 'Heavy', 'Severe'];
const CATS = ['Resale / Reuse', 'Refurbish', 'Material recovery', 'Landfill diversion'];

function hash(s: string) { let h = 7; for (const c of s) h = (h * 31 + c.charCodeAt(0)) >>> 0; return h; }

/** SIMULATED: deterministic pseudo-classification from the barcode. No ML inference occurs. */
export function simulateAnalysis(barcode: string): Analysis {
  const h = hash(barcode); const pick = <T,>(a: T[], o: number) => a[(h >> o) % a.length];
  const ci = (h >> 5) % CONDS.length;
  return { brand: pick(BRANDS, 1), model: pick(MODELS, 3), size: `US ${6 + ((h >> 7) % 8) + ((h & 1) ? 0.5 : 0)}`,
    color: pick(COLORS, 9), condition: CONDS[ci], wear_level: WEAR[ci], recycling_category: CATS[ci] };
}

export function seedScans(): Scan[] {
  const out: Scan[] = []; const now = Date.now();
  for (let i = 0; i < 26; i++) {
    const failed = i % 7 === 3;
    const ts = new Date(now - i * 3.1 * 3600_000 - (i % 4) * 600_000).toISOString();
    const barcode = `SHOE-${String(100 + i * 7).padStart(3, '0')}`;
    out.push({ scan_id: `SCAN-${String(26 - i).padStart(4, '0')}`, barcode, timestamp: ts,
      status: failed ? 'failed' : 'completed', cameras: CAMERAS.map(c => c.key),
      images_captured: failed ? 3 : 5, analysis_status: 'not_processed', mode: 'demo' });
  }
  return out;
}
