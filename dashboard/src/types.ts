export type ScanStatus = 'completed' | 'failed';
export interface Analysis { brand: string; model: string; size: string; color: string; condition: string; wear_level: string; recycling_category: string; }
/** Matches the metadata JSON contract; swap `mode` to "live" when real hardware is wired in. */
export interface Scan {
  scan_id: string; barcode: string; timestamp: string; status: ScanStatus;
  cameras: string[]; images_captured: number;
  analysis_status: 'not_processed' | 'demo_simulated'; mode: 'demo' | 'live';
  analysis?: Analysis;
}
export interface Camera { key: string; label: string; short: string; }
