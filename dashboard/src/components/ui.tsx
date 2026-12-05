import type { ReactNode } from 'react';
export const Card = ({ children, className = '' }: { children: ReactNode; className?: string }) =>
  <div className={`overflow-hidden rounded-[20px] border border-[#e8edf4] bg-white shadow-[0_5px_22px_rgba(32,57,100,.035)] ${className}`}>{children}</div>;
export const Title = ({ children, right }: { children: ReactNode; right?: ReactNode }) =>
  <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#f0f3f8] px-6 py-[19px]"><h2 className="flex items-center gap-2 text-[14px] font-bold tracking-[-.01em] text-[#293952]">{children}</h2>{right}</div>;
const tone: Record<string, string> = {
  completed: 'text-[#238a68] bg-[#eaf8f2] ring-[#d5eee4]',
  failed: 'text-[#c55d65] bg-[#fff0f0] ring-[#f7dddd]',
  demo: 'text-[#a77735] bg-[#fff7e8] ring-[#f4e7d0]',
  info: 'text-[#417bb8] bg-[#ebf3ff] ring-[#dceaf9]',
};
export const Badge = ({ kind, children }: { kind: keyof typeof tone; children: ReactNode }) =>
  <span className={`inline-flex items-center gap-1 whitespace-nowrap rounded-full px-2.5 py-1 text-[11px] font-semibold ring-1 ring-inset ${tone[kind]}`}>{children}</span>;
export const PrimaryButtonClass = 'inline-flex items-center justify-center gap-2 rounded-xl bg-[#397de0] px-4 py-2.5 text-[13px] font-semibold text-white shadow-[0_4px_12px_rgba(57,125,224,.18)] transition-all hover:bg-[#2c70d4] hover:shadow-[0_5px_18px_rgba(57,125,224,.23)] disabled:cursor-not-allowed disabled:opacity-40';
export const SecondaryButtonClass = 'inline-flex items-center justify-center gap-2 rounded-xl border border-[#e3eaf4] bg-white px-4 py-2.5 text-[13px] font-semibold text-[#63748f] transition-colors hover:bg-[#f6f9ff] disabled:cursor-not-allowed disabled:opacity-40';
export const InputClass = 'w-full rounded-xl border border-[#e4ebf4] bg-[#fafcff] px-4 py-3 text-[13px] text-[#344662] placeholder-[#abb7c6] shadow-[inset_0_1px_1px_rgba(30,56,95,.02)] outline-none transition-all focus:border-[#a7c4f0] focus:bg-white focus:ring-[3px] focus:ring-[#e7f0ff] disabled:opacity-50';
