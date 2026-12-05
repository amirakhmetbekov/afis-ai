# AFIS — Automated Footwear Inspection System

Group 9 · Atlas AI — Senior Design dashboard prototype.

## Start on Windows (VS Code)

1. Extract the ZIP to a new folder.
2. Open **that** folder in VS Code, the one containing `package.json` and `src`.
3. Open Terminal and run:

   ```powershell
   npm install
   npm run dev
   ```

4. Open the localhost URL shown in the terminal (typically http://localhost:5173/).

## What's changed

- New name: **Automated Footwear Inspection System (AFIS)** in the sidebar and browser tab.
- Updated Apple-inspired light UI across Overview, New Scan, Scan History, and scan details.
- Existing demo scanning workflow, simulated cameras, scan history, JSON export, and simulated analysis retained.

The current app is **demo-only**, and the hardware/AI models are **not connected**.

## Notes

This source package does not include `node_modules`. Dependencies are installed locally with `npm install`.
