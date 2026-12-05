import { Download, FlaskConical, X } from 'lucide-react';
import type { Analysis, Scan } from '../types';
import { CAMERAS, placeholder, simulateAnalysis } from '../data';
import { Badge, Card, Title, PrimaryButtonClass, SecondaryButtonClass } from './ui';

export function downloadJson(scan: Scan) {
  const blob = new Blob([JSON.stringify(scan, null, 2)], { type: 'application/json' });
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = `${scan.scan_id}.json`; a.click();
  URL.revokeObjectURL(a.href);
}

interface Props { scan: Scan; images?: Record<string, string>; onClose?: () => void; onAnalyze: (id: string, a: Analysis) => void; }

export default function ScanDetail({ scan, images = {}, onClose, onAnalyze }: Props) {
  const a = scan.analysis;
  const rows: [string, string | undefined][] = [['Brand', a?.brand], ['Model', a?.model], ['Shoe size', a?.size], ['Color', a?.color],
    ['Condition', a?.condition], ['Wear level', a?.wear_level], ['Recycling category', a?.recycling_category]];
  return (
    <Card>
      <Title right={<div className="flex flex-wrap items-center gap-2">
        <button onClick={() => downloadJson(scan)} className={`${PrimaryButtonClass} px-3 py-2 text-[11px]`}><Download size={14} />Download JSON</button>
        {onClose && <button onClick={onClose} aria-label="Close" className={`${SecondaryButtonClass} px-2.5 py-2`}><X size={16} /></button>}
      </div>}><span className="flex flex-wrap items-center gap-2">{scan.scan_id} <span className="font-medium text-[#94a1b2]">· {scan.barcode}</span> <Badge kind={scan.status}>{scan.status}</Badge></span></Title>
      <div className="grid gap-6 p-5 sm:p-6 lg:grid-cols-5">
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:col-span-3">
          {CAMERAS.map(c => {
            const ok = scan.status === 'completed' || ['top', 'left', 'right'].includes(c.key);
            return <figure key={c.key} className="overflow-hidden rounded-[14px] border border-[#e8edf5] bg-[#fafcff]">
              {ok ? <img src={images[c.key] ?? placeholder(c.short)} alt={c.label} className="aspect-[16/10] w-full object-cover" />
                : <div className="grid aspect-[16/10] place-items-center bg-[#fff6f6] text-[11px] text-[#c2777d]">No frame (timeout)</div>}
              <figcaption className="px-3 py-2 text-[11px] font-semibold text-[#8193ae]">{c.short}</figcaption></figure>;
          })}
        </div>
        <div className="space-y-5 lg:col-span-2">
          <div>
            <div className="mb-3 flex flex-wrap items-center gap-2 text-[13px] font-bold text-[#3b526e]">Shoe analysis <Badge kind="demo">Simulated results</Badge></div>
            {a ? <dl className="divide-y divide-[#edf1f7] overflow-hidden rounded-[13px] border border-[#e9eef5] text-[12px]">
              {rows.map(([k, v]) => <div key={k} className="flex justify-between gap-2 px-3.5 py-2.5"><dt className="text-[#8293a9]">{k}</dt><dd className="text-right font-semibold text-[#4d6483]">{v}</dd></div>)}</dl>
              : <button onClick={() => onAnalyze(scan.scan_id, simulateAnalysis(scan.barcode))} disabled={scan.status !== 'completed'}
                  className={SecondaryButtonClass}><FlaskConical size={15} />Generate simulated analysis</button>}
            <p className="mt-2 text-[11px] leading-relaxed text-[#9faebf]">Placeholder values only. No machine-learning model is running.</p>
          </div>
          <div>
            <div className="mb-2 text-[11px] font-bold uppercase tracking-[.1em] text-[#8d9eb4]">Metadata · JSON</div>
            <pre className="max-h-64 overflow-auto rounded-[14px] border border-[#e8edf5] bg-[#f8faff] p-4 text-[11px] leading-relaxed text-[#6784a6]">{JSON.stringify(scan, null, 2)}</pre>
          </div>
        </div>
      </div>
    </Card>
  );
}
