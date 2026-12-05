import { useState } from 'react';
import { Eye, Search } from 'lucide-react';
import type { Analysis, Scan } from '../types';
import { Badge, Card, InputClass } from '../components/ui';
import ScanDetail from '../components/ScanDetail';

interface Props { scans: Scan[]; selected: string | null; setSelected: (id: string | null) => void; onAnalyze: (id: string, a: Analysis) => void; }
export default function History({ scans, selected, setSelected, onAnalyze }: Props) {
  const [q, setQ] = useState(''); const [f, setF] = useState('all');
  const rows = scans.filter(s => (f === 'all' || s.status === f) && `${s.scan_id} ${s.barcode}`.toLowerCase().includes(q.toLowerCase()));
  const live = selected ? scans.find(s => s.scan_id === selected) : undefined;
  return (
    <div className="space-y-7">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div><div className="mb-2 text-[11px] font-bold uppercase tracking-[.16em] text-[#81a0ca]">Data library</div><h1 className="text-[29px] font-bold tracking-[-.045em] text-[#26374f] sm:text-[34px]">Scan history</h1><p className="mt-1.5 text-[13px] text-[#8b9aaf]">Find, review, and export past inspection records.</p></div>
        <span className="rounded-full border border-[#e5ecf5] bg-white px-3 py-1.5 text-[11px] font-semibold text-[#8193ae]">{scans.length} records · Demo</span>
      </div>
      {live && <ScanDetail scan={live} onClose={() => setSelected(null)} onAnalyze={onAnalyze} />}
      <Card>
        <div className="flex flex-wrap items-center gap-3 border-b border-[#edf1f7] p-5 sm:p-6">
          <label className="relative min-w-[210px] flex-1"><Search size={17} className="absolute left-4 top-3.5 text-[#9fb0c6]" />
            <input value={q} onChange={e => setQ(e.target.value)} placeholder="Search scan ID or barcode"
              className={`${InputClass} pl-11`} /></label>
          <select aria-label="Filter by scan status" value={f} onChange={e => setF(e.target.value)} className={`${InputClass} max-w-[180px] cursor-pointer`}>
            <option value="all">All statuses</option><option value="completed">Completed</option><option value="failed">Failed</option></select>
        </div>
        <div className="overflow-x-auto"><table className="w-full text-[12px]">
          <thead className="bg-[#fbfcff] text-left text-[#91a1b7]"><tr>{['Scan ID', 'Barcode', 'Date and time', 'Images', 'Status', ''].map((h, i) => <th key={i} className="whitespace-nowrap px-5 py-4 text-[11px] font-bold sm:px-6">{h}</th>)}</tr></thead>
          <tbody className="divide-y divide-[#f0f3f8]">{rows.map(s => <tr key={s.scan_id} className="transition-colors hover:bg-[#f9fbff]">
            <td className="whitespace-nowrap px-5 py-4 font-bold text-[#3b5577] sm:px-6">{s.scan_id}</td><td className="px-5 py-4 font-medium text-[#697c97] sm:px-6">{s.barcode}</td>
            <td className="whitespace-nowrap px-5 py-4 text-[#91a0b4] sm:px-6">{new Date(s.timestamp).toLocaleString()}</td><td className="px-5 py-4 font-semibold text-[#6e87a9] sm:px-6">{s.images_captured}/5</td>
            <td className="px-5 py-4 sm:px-6"><Badge kind={s.status}>{s.status}</Badge></td>
            <td className="whitespace-nowrap px-5 py-4 text-right sm:px-6"><button onClick={() => { setSelected(s.scan_id); window.scrollTo({ top: 0, behavior: 'smooth' }); }}
              className="inline-flex items-center gap-1.5 text-[11px] font-bold text-[#5e92d3] transition-colors hover:text-[#276bbb]"><Eye size={15} />View details</button></td></tr>)}
            {rows.length === 0 && <tr><td colSpan={6} className="px-5 py-14 text-center text-[#9eacbd]">No scans match. Clear the search or change the filter.</td></tr>}</tbody>
        </table></div>
      </Card>
    </div>
  );
}
