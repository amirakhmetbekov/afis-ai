import { useEffect, useRef, useState } from 'react';
import { Camera as CamIcon, Play, RotateCcw, ScanBarcode, Square, Upload } from 'lucide-react';
import type { Analysis, Scan } from '../types';
import { CAMERAS, placeholder } from '../data';
import { Badge, Card, Title, InputClass, PrimaryButtonClass, SecondaryButtonClass } from '../components/ui';
import ScanDetail from '../components/ScanDetail';

type Phase = 'idle' | 'verifying' | 'ready' | 'scanning' | 'done';
type Cam = 'ready' | 'capturing' | 'captured' | 'error';
const sleep = (ms: number) => new Promise(r => setTimeout(r, ms));

interface Props { nextId: () => string; add: (s: Scan) => void; onAnalyze: (id: string, a: Analysis) => void; scans: Scan[]; onBusy: (b: boolean) => void; }

export default function NewScan({ nextId, add, onAnalyze, scans, onBusy }: Props) {
  const [barcode, setBarcode] = useState(''); const [phase, setPhase] = useState<Phase>('idle');
  const [msg, setMsg] = useState('Enter or scan a shoe barcode to begin.'); const [error, setError] = useState('');
  const [progress, setProgress] = useState(0); const [cams, setCams] = useState<Record<string, Cam>>({});
  const [images, setImages] = useState<Record<string, string>>({}); const [resultId, setResultId] = useState<string | null>(null);
  const cancelled = useRef(false);
  useEffect(() => { onBusy(phase === 'scanning'); }, [phase]);

  const camState = (k: string): Cam => cams[k] ?? 'ready';
  const reset = () => { cancelled.current = true; setBarcode(''); setPhase('idle'); setProgress(0); setCams({}); setError(''); setResultId(null); setMsg('Enter or scan a shoe barcode to begin.'); };

  async function verify() {
    const id = barcode.trim().toUpperCase(); setError('');
    if (!/^SHOE-\d{3,}$/.test(id)) { setError('Barcode must look like SHOE-001.'); return; }
    setBarcode(id); setPhase('verifying'); setMsg(`Verifying ${id}…`); await sleep(700);
    setPhase('ready'); setMsg(`${id} verified (simulated lookup). Ready to scan.`);
  }

  async function start() {
    cancelled.current = false; setPhase('scanning'); setProgress(0); setCams({}); setResultId(null);
    const failAt = Math.random() < 0.12 ? 3 + Math.floor(Math.random() * 2) : -1; // simulated camera timeout
    let captured = 0;
    setMsg('Setting LED lighting (simulated)…'); await sleep(900);
    for (let i = 0; i < CAMERAS.length; i++) {
      if (cancelled.current) return;
      const c = CAMERAS[i];
      setCams(p => ({ ...p, [c.key]: 'capturing' })); setMsg(`Capturing ${c.label}…`);
      await sleep(1100 + Math.random() * 500);
      if (cancelled.current) return;
      if (i === failAt) { setCams(p => ({ ...p, [c.key]: 'error' })); setMsg(`${c.label} timed out.`); }
      else { captured++; setCams(p => ({ ...p, [c.key]: 'captured' })); }
      setProgress(((i + 1) / CAMERAS.length) * 100);
    }
    setMsg('Writing metadata to storage (simulated)…'); await sleep(600);
    if (cancelled.current) return;
    const scan: Scan = { scan_id: nextId(), barcode, timestamp: new Date().toISOString(), status: captured === 5 ? 'completed' : 'failed',
      cameras: CAMERAS.map(c => c.key), images_captured: captured, analysis_status: 'not_processed', mode: 'demo' };
    add(scan); setResultId(scan.scan_id); setPhase('done');
    setMsg(scan.status === 'completed' ? `${scan.scan_id} saved. All 5 images captured.` : `${scan.scan_id} saved as failed. Reset and rescan this shoe.`);
  }

  const cancel = () => { cancelled.current = true; setPhase('ready'); setProgress(0); setCams({}); setMsg('Scan cancelled. Nothing was saved.'); };
  const upload = (key: string, f?: File) => { if (f) setImages(p => ({ ...p, [key]: URL.createObjectURL(f) })); };
  const result = resultId ? scans.find(s => s.scan_id === resultId) : undefined;
  const busy = phase === 'scanning' || phase === 'verifying';
  const camBadge = (s: Cam) => s === 'captured' ? 'completed' : s === 'error' ? 'failed' : 'info';

  return (
    <div className="space-y-7">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <div className="mb-2 text-[11px] font-bold uppercase tracking-[.16em] text-[#81a0ca]">Capture workspace</div>
          <h1 className="text-[29px] font-bold tracking-[-.045em] text-[#26374f] sm:text-[34px]">New scan</h1>
          <p className="mt-1.5 text-[13px] text-[#8b9aaf]">Capture, review, and organize every angle of a shoe.</p>
        </div>
        <Badge kind="demo">Demo mode · simulated capture</Badge>
      </div>
      <Card>
        <div className="border-b border-[#eff2f7] px-6 py-5">
          <div className="flex items-center gap-3"><span className="grid h-10 w-10 place-items-center rounded-[14px] bg-[#eaf2ff] text-[#4785d8]"><ScanBarcode size={19}/></span>
            <div><h2 className="text-[14px] font-bold text-[#344866]">Start a new scan</h2><p className="mt-0.5 text-[11px] text-[#a0adbd]">Register a shoe ID before capturing images</p></div>
          </div>
        </div>
        <div className="grid gap-6 p-6 lg:grid-cols-5 lg:gap-10">
          <div className="space-y-3 lg:col-span-2">
            <label htmlFor="shoe-barcode" className="block text-[12px] font-semibold text-[#647995]">Barcode / Shoe ID</label>
            <div className="relative"><ScanBarcode size={17} className="absolute left-3.5 top-3.5 text-[#9badc3]" />
              <input id="shoe-barcode" value={barcode} disabled={busy || phase === 'ready' || phase === 'done'} onChange={e => setBarcode(e.target.value)}
                onKeyDown={e => e.key === 'Enter' && verify()} placeholder="e.g. SHOE-001"
                className={`${InputClass} pl-11`} /></div>
            {error && <p className="text-[12px] text-[#c8606c]" role="alert">{error}</p>}
            <div className="flex flex-wrap gap-2 pt-1">
              {phase === 'idle' && <button onClick={verify} className={SecondaryButtonClass}>Verify ID</button>}
              <button onClick={start} disabled={phase !== 'ready'} className={PrimaryButtonClass}><Play size={14} fill="currentColor" />Start scan</button>
              <button onClick={cancel} disabled={phase !== 'scanning'} className={`${SecondaryButtonClass} text-[#bc6d71]`}><Square size={13} />Cancel</button>
              <button onClick={reset} className={SecondaryButtonClass}><RotateCcw size={14} />Reset</button>
            </div>
          </div>
          <div className="flex flex-col justify-center space-y-4 rounded-[16px] border border-[#eaf0f9] bg-[#f8faff] p-5 lg:col-span-3">
            <div className="flex items-center justify-between gap-4"><span className="text-[12px] font-bold text-[#647d9e]">Capture progress</span><span className="text-[14px] font-bold tracking-[-.025em] text-[#4f8bdf]">{Math.round(progress)}%</span></div>
            <div role="progressbar" aria-valuemin={0} aria-valuemax={100} aria-valuenow={Math.round(progress)} className="h-2.5 overflow-hidden rounded-full bg-[#e5ecf7]"><div className="h-full rounded-full bg-gradient-to-r from-[#94c0f8] to-[#4d90e7] transition-all duration-700" style={{ width: `${progress}%` }} /></div>
            <p aria-live="polite" className="min-h-[32px] text-[12px] leading-relaxed text-[#8e9db1]">{msg}</p>
          </div>
        </div>
      </Card>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div><h2 className="text-[17px] font-bold tracking-[-.02em] text-[#324562]">Camera monitoring</h2><p className="mt-1 text-[12px] text-[#9aa9ba]">Five viewpoints · demonstration feeds</p></div>
        <span className="rounded-full border border-[#dfeee8] bg-[#f3fbf7] px-3 py-1.5 text-[11px] font-semibold text-[#5d9b83]">5 simulated cameras</span>
      </div>
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        {CAMERAS.map(c => { const s = camState(c.key); return (
          <Card key={c.key} className="transition-transform duration-200 hover:-translate-y-0.5">
            <div className="flex items-center justify-between gap-3 px-5 py-4">
              <span className="flex items-center gap-2 text-[12px] font-bold text-[#3d5371]"><CamIcon size={16} className="text-[#7b9ecc]" />{c.label}</span>
              <span className="flex shrink-0 items-center gap-1.5 text-[10px] font-medium text-[#75a891]"><span className="h-1.5 w-1.5 rounded-full bg-[#81c7a5]" />Connected (sim)</span>
            </div>
            <div className="relative mx-3 aspect-[16/10] overflow-hidden rounded-[12px] border border-[#edf1f7] bg-[#edf3fa]">
              <img src={images[c.key] ?? placeholder(c.short)} alt={`${c.short} preview`} className="h-full w-full object-cover" />
              {s === 'capturing' && <div className="scanline absolute inset-0" />}
            </div>
            <div className="flex items-center justify-between gap-2 px-5 py-4"><Badge kind={camBadge(s)}>{s === 'ready' ? 'Ready' : s === 'capturing' ? 'Capturing…' : s === 'captured' ? 'Captured' : 'Timed out'}</Badge>
              <label className="flex cursor-pointer items-center gap-1.5 text-[11px] font-semibold text-[#7596bf] transition-colors hover:text-[#3278d5]"><Upload size={13} />Upload sample
                <input type="file" accept="image/*" className="hidden" onChange={e => upload(c.key, e.target.files?.[0])} /></label></div>
          </Card>); })}
      </div>
      {result && <><div className="pt-2"><h2 className="text-[17px] font-bold tracking-[-.02em] text-[#324562]">Scan review</h2></div><ScanDetail scan={result} images={images} onAnalyze={onAnalyze} /></>}
    </div>
  );
}
