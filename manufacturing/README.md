# Factory Manufacturing Package (`manufacturing/`)

Complete, vendor-ready production files for PCB/PCBA fabrication, 3D printing / injection molding, cable-harness assembly, End-of-Line QC testing, and regulatory packaging.

👉 **Start here for RFQs & cost estimates:** [`README_RFQ.md`](README_RFQ.md)

## Subdirectories
- [`pcb/`](pcb/README.md) — KiCad 8 projects, RS-274X Gerbers + Excellon drills, JLCPCB Gerber ZIPs, LCSC BOMs, and Pick-and-Place CPLs for both `hat-carrier` and `receiver-midi` boards.
- [`mechanical/`](mechanical/README.md) — Parametric OpenSCAD models, binary STLs, tolerances, and fastener BOM for the Receiver Stompbox & Hat Crown mounts.
- [`harness/`](harness/README.md) — Cable & chin-sensor assembly specifications (`BO-HAR-001`..`004`) and dimensioned blueprint SVG.
- [`qa/`](qa/README.md) — Factory EoL Test SOP, automated Python QC test fixture, regulatory roadmap, and retail/school packaging BOM.

Regenerate all PCBs, Gerbers, BOM/CPLs, and STLs deterministically with:
```bash
python tools/generate_manufacturing.py
```
