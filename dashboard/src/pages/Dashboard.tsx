import { ArrowUpRight, CalendarCheck, CheckCircle2, Footprints, ScanLine, XCircle } from 'lucide-react';
import type { Scan } from '../types';
import { Badge, Card, Title } from '../components/ui';

const metricColors = ['bg-[#edf4ff] text-[#4687dd]', 'bg-[#eff5ff] text-[#6999d9]', 'bg-[#e9f8f2] text-[#4caa89]', 'bg-[#fff2f1] text-[#d78684]'];

export default function Dashboard({ scans, onOpen }: { scans: Scan[]; onOpen: (s: Scan) => void }) {
  const today = new Date().toDateString();
  const ok = scans.filter(s => s.status === 'completed').length;
  const stats = [
    { label: 'Total shoes scanned', v: scans.length, Icon: Footprints },
    { label: 'Scans completed today', v: scans.filter(s => new Date(s.timestamp).toDateString() === today).length, Icon: CalendarCheck },
    { label: 'Successful scans', v: ok, Icon: CheckCircle2 },
    { label: 'Failed scans', v: scans.length - ok, Icon: XCircle },
  ];
  const days = Array.from({ length: 7 }, (_, i) => { const d = new Date(); d.setDate(d.getDate() - (6 - i)); return d; });
  const counts = days.map(d => scans.filter(s => new Date(s.timestamp).toDateString() === d.toDateString()).length);
  const max = Math.max(1, ...counts);
  return (
    <div className="space-y-7">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <div className="mb-2 text-[11px] font-bold uppercase tracking-[.16em] text-[#81a0ca]">Station intelligence</div>
          <h1 className="text-[29px] font-bold tracking-[-.045em] text-[#26374f] sm:text-[34px]">Station overview</h1>
          <p className="mt-1.5 text-[13px] text-[#8b9aaf]">A clear view of your footwear inspection workflow.</p>
        </div>
        <div className="flex items-center gap-2.5 rounded-full border border-[#e7eefa] bg-white px-3.5 py-2 text-[12px] font-medium text-[#7d8da4] shadow-sm">
          <span className="h-2 w-2 rounded-full bg-[#78c3a6]" /> Demo data <span className="text-[#c9d1dc]">·</span> Hardware not connected
        </div>
      </div>
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {stats.map(({ label, v, Icon }, i) => <Card key={label} className="p-5 transition-transform duration-200 hover:-translate-y-0.5">
          <div className="flex items-start justify-between">
            <span className="text-[12px] font-semibold text-[#8b9aae]">{label}</span>
            <div className={`grid h-10 w-10 shrink-0 place-items-center rounded-[13px] ${metricColors[i]}`}><Icon size={19} strokeWidth={1.8}/></div>
          </div>
          <div className="mt-2 text-[36px] font-bold leading-tight tracking-[-.055em] text-[#273a54]">{v}</div>
          <div className="mt-3 flex items-center gap-1.5 text-[11px] font-medium text-[#a5b0bf]"><span className="h-1.5 w-1.5 rounded-full bg-[#9ab5d9]"/> Sample station metrics</div>
        </Card>)}
      </div>
      <div className="grid gap-5 xl:grid-cols-5">
        <Card className="xl:col-span-2">
          <Title right={<span className="rounded-full bg-[#f3f7fc] px-2.5 py-1 text-[11px] font-semibold text-[#91a0b5]">Last 7 days</span>}>Scan activity</Title>
          <div className="p-4 pt-5 sm:p-6">
            <div className="mb-1 flex items-baseline gap-2"><span className="text-[24px] font-bold tracking-[-.04em] text-[#314867]">{counts.reduce((a,b)=>a+b,0)}</span><span className="text-[11px] text-[#9ca9bc]">scans in the last week</span></div>
            <svg viewBox="0 0 328 170" className="mt-1 w-full" role="img" aria-label="Bar chart showing simulated scanning activity for the last seven days">
              <defs><linearGradient id="barFill" x1="0" x2="0" y1="0" y2="1"><stop offset="0%" stopColor="#5896ee" /><stop offset="100%" stopColor="#b3d2ff" /></linearGradient></defs>
              {[0,1,2,3].map(i => <line key={i} x1="8" x2="320" y1={26+i*33} y2={26+i*33} stroke="#ecf0f6" strokeWidth="1" strokeDasharray={i===3?'0':'3 5'}/>)}
              {counts.map((c, i) => { const h = Math.max(4,(c / max) * 105); return <g key={i}>
                <rect x={i * 46 + 17} y={137 - h} width="28" height={h} rx="7" fill={i === 6 ? '#4a8ee9' : 'url(#barFill)'} opacity={i===6?1:.8} />
                <text x={i * 46 + 31} y={129 - h} fill="#7b8ea8" fontSize="11" fontWeight="600" textAnchor="middle">{c}</text>
                <text x={i * 46 + 31} y="162" fill="#99a7ba" fontSize="11" textAnchor="middle">{days[i].toLocaleDateString('en-US', { weekday: 'short' })}</text>
              </g>; })}
            </svg>
          </div>
        </Card>
        <Card className="xl:col-span-3">
          <Title right={<div className="flex items-center gap-1 text-[11px] font-semibold text-[#8da5c5]"><ScanLine size={14}/> Recent records</div>}>Recent scanning activity</Title>
          <div className="divide-y divide-[#f0f3f8]">
            {scans.slice(0, 7).map(s => <button key={s.scan_id} onClick={() => onOpen(s)} className="group flex w-full items-center justify-between gap-3 px-5 py-[13px] text-left transition-colors hover:bg-[#f8fbff] sm:px-6">
              <span className="flex min-w-0 items-center gap-3">
                <span className="grid h-9 w-9 shrink-0 place-items-center rounded-[12px] bg-[#f1f5fb] text-[#7194c3]"><Footprints size={17} strokeWidth={1.7}/></span>
                <span className="min-w-0"><span className="block text-[12px] font-bold text-[#394f6b]">{s.scan_id}</span><span className="block text-[11px] text-[#a1adbd]">{s.barcode}</span></span>
              </span>
              <span className="flex shrink-0 items-center gap-2.5"><span className="hidden text-[11px] text-[#a4afbe] md:inline">{new Date(s.timestamp).toLocaleDateString('en-US',{month:'short',day:'numeric'})}</span><Badge kind={s.status}>{s.status}</Badge><ArrowUpRight size={15} className="hidden text-[#c1cee0] transition-colors group-hover:text-[#6a94d5] sm:inline"/></span>
            </button>)}
          </div>
        </Card>
      </div>
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-[18px] border border-[#dfeaf8] bg-[#eef5ff]/75 px-5 py-4 text-[12px] text-[#6984a8]">
        <span><strong className="font-bold text-[#466c9e]">AFIS prototype</strong> — simulated capture and analysis only. Hardware integration is a future project milestone.</span>
        <span className="font-semibold text-[#7ba0cc]">Group 9 · Atlas AI</span>
      </div>
    </div>
  );
}
