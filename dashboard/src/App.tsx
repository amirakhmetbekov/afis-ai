import { useState } from 'react';
import { History as HistoryIcon, LayoutDashboard, ScanLine, Layers3, RotateCcw, CircleHelp, ArrowUpRight } from 'lucide-react';
import { useScans } from './store';
import type { Analysis } from './types';
import Dashboard from './pages/Dashboard';
import NewScan from './pages/NewScan';
import History from './pages/History';

type Page = 'dashboard' | 'scan' | 'history';
const NAV = [
  { id: 'dashboard', label: 'Overview', Icon: LayoutDashboard },
  { id: 'scan', label: 'New scan', Icon: ScanLine },
  { id: 'history', label: 'Scan history', Icon: HistoryIcon },
] as const;
const PAGE_TITLES: Record<Page, string> = {dashboard: 'Overview', scan: 'New scan', history: 'Scan history'};

export default function App() {
  const [page, setPage] = useState<Page>('dashboard');
  const [scanning, setScanning] = useState(false);
  const [selected, setSelected] = useState<string | null>(null);
  const { scans, nextId, add, update, reset } = useScans();
  const analyze = (id: string, a: Analysis) => update(id, { analysis: a, analysis_status: 'demo_simulated' });
  return (
    <div className="min-h-screen bg-[#f6f8fc] text-slate-800 lg:flex">
      <aside className="relative z-10 border-b border-[#e8ecf3] bg-white/85 backdrop-blur-xl lg:sticky lg:top-0 lg:flex lg:h-screen lg:w-[274px] lg:shrink-0 lg:flex-col lg:border-b-0 lg:border-r">
        <div className="px-5 pb-5 pt-6 lg:px-6 lg:pb-11 lg:pt-9">
          <div className="flex items-start gap-3.5">
            <div className="grid h-11 w-11 shrink-0 place-items-center rounded-[15px] bg-gradient-to-br from-[#eaf2ff] to-[#dbe8ff] text-[#3370cf] ring-1 ring-[#cfddf4]/80">
              <Layers3 size={23} strokeWidth={1.8} />
            </div>
            <div className="min-w-0 pt-0.5">
              <div className="text-[15px] font-bold leading-[1.28] tracking-[-.035em] text-[#1f304b]">Automated Footwear<br />Inspection System</div>
              <div className="mt-1.5 text-[11px] font-medium tracking-[.01em] text-[#8090a7]">AFIS <span className="px-1">·</span> Group 9 <span className="px-1">·</span> Atlas AI</div>
            </div>
          </div>
        </div>
        <div className="hidden px-6 pb-3 text-[10px] font-bold uppercase tracking-[.16em] text-[#a1adbe] lg:block">Workspace</div>
        <nav aria-label="Main navigation" className="flex gap-1.5 overflow-x-auto px-4 pb-4 lg:flex-col lg:gap-1 lg:px-4 lg:pb-0">
          {NAV.map(({ id, label, Icon }) => <button key={id} onClick={() => setPage(id)} aria-current={page === id ? 'page' : undefined}
            className={`group flex items-center gap-3 whitespace-nowrap rounded-[13px] px-4 py-3 text-[13px] font-semibold transition-all duration-200 ${page === id ? 'bg-[#ecf3ff] text-[#2d69c3] shadow-[inset_0_0_0_1px_rgba(77,126,207,.06)]' : 'text-[#78869a] hover:bg-[#f4f6fa] hover:text-[#334561]'}`}>
            <Icon size={18} strokeWidth={1.8} className={page === id ? 'text-[#4380de]' : 'text-[#97a5b7] group-hover:text-[#6381ac]'} />{label}
          </button>)}
        </nav>
        <div className="hidden flex-1 lg:block" />
        <div className="hidden px-5 pb-7 lg:block">
          <div className="rounded-[18px] border border-[#e9eef5] bg-[#f8fafd] p-4">
            <div className="flex items-center justify-between gap-3">
              <span className="text-[12px] font-semibold text-[#53647d]">Station status</span>
              <span className={`h-2.5 w-2.5 rounded-full ${scanning ? 'bg-amber-400 animate-pulse' : 'bg-emerald-400'}`} />
            </div>
            <p className="mt-1.5 text-[13px] font-bold text-[#263853]">{scanning ? 'Scanning in progress' : 'Demo environment'}</p>
            <p className="mt-1 text-[11px] leading-relaxed text-[#92a0b2]">Hardware connection not active</p>
          </div>
          <button onClick={() => { if (confirm('Reset demo history to sample data?')) reset(); }} className="mt-4 flex items-center gap-2 px-2 text-[12px] font-medium text-[#8796ab] transition-colors hover:text-[#396fbe]">
            <RotateCcw size={13} /> Reset demo data
          </button>
          <div className="mt-7 flex items-center justify-between border-t border-[#edf0f5] px-2 pt-5">
            <span className="flex items-center gap-2 text-[11px] font-semibold text-[#a2afbf]"><CircleHelp size={14}/> AFIS Prototype</span>
            <ArrowUpRight size={14} className="text-[#b6c1d1]" />
          </div>
        </div>
      </aside>
      <main className="min-w-0 flex-1">
        <header className="flex items-center justify-between gap-3 border-b border-[#e9edf4]/80 bg-white/50 px-5 py-4 backdrop-blur-md sm:px-8 lg:px-11">
          <div className="flex items-center gap-2 text-[12px] font-medium text-[#91a0b2]"><span>AFIS Workspace</span><span className="text-[#c0c9d6]">/</span><span className="font-semibold text-[#516582]">{PAGE_TITLES[page]}</span></div>
          <div className="flex items-center gap-2.5">
            <span className="hidden rounded-full border border-[#e5ebf4] bg-white px-3 py-1.5 text-[11px] font-semibold text-[#6980a1] shadow-sm sm:inline-flex">Prototype v0.1</span>
            <span className="grid h-8 w-8 place-items-center rounded-full bg-[#e8effa] text-[11px] font-bold text-[#5779ad]">G9</span>
          </div>
        </header>
        <div className="mx-auto max-w-[1440px] space-y-6 px-5 py-7 sm:px-8 lg:px-11 lg:py-10">
          {page === 'dashboard' && <Dashboard scans={scans} onOpen={s => { setSelected(s.scan_id); setPage('history'); }} />}
          {page === 'scan' && <NewScan nextId={nextId} add={add} onAnalyze={analyze} scans={scans} onBusy={setScanning} />}
          {page === 'history' && <History scans={scans} selected={selected} setSelected={setSelected} onAnalyze={analyze} />}
        </div>
      </main>
    </div>
  );
}
