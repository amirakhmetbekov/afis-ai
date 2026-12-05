import { useEffect, useState } from 'react';
import type { Scan } from './types';
import { seedScans } from './data';

const KEY = 'shoe-scans-demo-v1';
/** FUTURE: replace localStorage with fetch() calls to the FastAPI backend (GET/POST /scans). */
export function useScans() {
  const [scans, setScans] = useState<Scan[]>(() => {
    try { const r = localStorage.getItem(KEY); if (r) return JSON.parse(r); } catch { /* ignore */ }
    return seedScans();
  });
  useEffect(() => { try { localStorage.setItem(KEY, JSON.stringify(scans)); } catch { /* ignore */ } }, [scans]);
  const nextId = () => `SCAN-${String(Math.max(0, ...scans.map(s => parseInt(s.scan_id.slice(5), 10) || 0)) + 1).padStart(4, '0')}`;
  return {
    scans, nextId,
    add: (s: Scan) => setScans(p => [s, ...p]),
    update: (id: string, patch: Partial<Scan>) => setScans(p => p.map(s => (s.scan_id === id ? { ...s, ...patch } : s))),
    reset: () => setScans(seedScans()),
  };
}
