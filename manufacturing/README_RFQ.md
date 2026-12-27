# Beard Organ v2.0 — Manufacturer RFQ & Production Package

This directory (`manufacturing/`) contains everything required to send **Beard Organ** directly to PCB/PCBA factories (JLCPCB, PCBWay, Seeed Fusion), 3D-print/injection-molding houses, cable-harness suppliers, and final kitting/QA assembly lines.

---

## 1. Quick-Send File Map (What Goes to Which Factory)

| Vendor Type | Files to Upload / Send | Notes |
|---|---|---|
| **PCB + SMT PCBA (JLCPCB / PCBWay / Seeed)** | `pcb/hat-carrier/beard-organ-hat-carrier-gerbers-jlcpcb.zip`<br>`pcb/hat-carrier/bom_jlcpcb.csv`<br>`pcb/hat-carrier/cpl_jlcpcb.csv`<br>*(and same 3 files from `pcb/receiver-midi/`)* | Ready-to-upload RS-274X Gerbers, Excellon `.drl`, LCSC C-code BOM, and Top-side Pick-and-Place CPL. KiCad 8 `.kicad_pcb` source included for DFM review. |
| **Enclosure & Hat Mounts (MJF / SLS / Injection)** | `mechanical/stl/*.stl` + `mechanical/*.scad`<br>`mechanical/DRAWINGS_AND_TOLERANCES.md` | 4 parts: Receiver Base, Receiver LED-Window Lid (**must be non-metallic!**), Hat Crown Cradle, 2×AAA Sweatband Clip. |
| **Cable & Chin-Pad Harness Factory** | `harness/CABLE_AND_CHIN_HARNESS_SPEC.md`<br>`harness/harness-drawing.svg` | 4 plug-and-play JST-PH harnesses (Chin Switch, Velostat FSR Pad, Temple Piezo, Brim NeoPixel). |
| **Final Assembly, Flashing & QC Station** | `qa/FACTORY_TEST_SOP.md` + `qa/factory_test_fixture.py`<br>`qa/COMPLIANCE_AND_PACKAGING.md`<br>+ CI-built `beard-organ-*-universal.hex` firmware | Automated EoL test script, serialization CSV logger, retail & school box packing BOM. |

---

## 2. PCB & PCBA Fabrication Specifications (RFQ Spec Sheet)

Apply these exact parameters when requesting quotes for **both** `beard-organ-hat-carrier` (`56.0 × 38.0 mm`) and `beard-organ-receiver-midi` (`98.0 × 56.0 mm`):

| Parameter | Specification |
|---|---|
| **Layers** | 2-Layer FR-4 (TG150, RoHS Lead-Free) |
| **Board Thickness** | `1.6 mm ± 10%` |
| **Copper Weight** | `1 oz (35 µm)` outer layers |
| **Surface Finish** | **ENIG (Electroless Nickel Immersion Gold)** recommended for low-resistance bolted micro:bit ring contacts *(HASL Lead-Free acceptable for prototypes)* |
| **Solder Mask** | Matte Black (or Royal Purple) both sides |
| **Silkscreen** | White, Top side (`F.SilkS`) |
| **Min Trace / Space** | `0.20 mm / 0.20 mm` (standard, zero surcharge) |
| **Min Drill Hole** | `0.40 mm` vias; `4.00 mm` PTH micro:bit ring pads (exact `9.525 mm` pitch!) |
| **Assembly Standard** | **IPC-A-610 Class 2**, Lead-Free RoHS (`SAC305` solder paste), AOI inspection required |
| **Board 1 (`hat-carrier`) SMT** | Top-side SMT + 3× JST-PH THT/SMD headers (`J1`, `J2`, `J3`) + `SW1` |
| **Board 2 (`receiver-midi`) SMT** | Top-side SMT (`U1`, `U2`, passives, LEDs, `SW_PANIC`) + Wave/Selective THT (`J_DIN_OUT`, `J_DIN_IN`, `J_TRS_OUT`, `J_FOOT`). *Optional cost-down SKU: mark `U2`, `D1`, `R3`, `R4`, `R5`, `J_DIN_IN` as **DNP** to ship MIDI-OUT-only!* |

---

## 3. Estimated Landed Unit Cost (EXW China / Asia, Excluding BBC micro:bit Modules)

> *Pricing is indicative for planning RFQs; verify live LCSC/mold quotes before PO.*

| Cost Element | Prototype (5 units) | Pilot Run (100 units) | Mass Production (1,000 units) |
|---|---:|---:|---:|
| Hat Carrier PCBA (`BO-PCB-HAT`) | $6.50 | $2.40 | $1.15 |
| Receiver MIDI PCBA (`BO-PCB-RX`, full MIDI Out+In) | $11.50 | $4.80 | $2.45 |
| Mechanical Plastics (4 parts: MJF/SLS @ 5–100; Injection @ 1k*) | $18.00 | $8.50 | $1.65* |
| Chin Harness (`BO-HAR-001` SW + `BO-HAR-002` Velostat FSR) | $9.00 | $4.20 | $1.90 |
| Fasteners, 2×AAA Holder, Silicone Feet, Velcro, Retail Box | $6.00 | $3.10 | $1.45 |
| Factory Assembly, Flashing & EoL QC Test | $5.00 | $2.50 | $1.20 |
| **Total Beard Organ Hardware Kit (excl. 2× micro:bit)** | **~$56.00** | **~$25.50** | **~$9.80** |
| *Add 2× BBC micro:bit V2 (bulk educational/OEM tray)* | *~$34.00* | *~$30.00* | *~$27.00* |
| **Complete Turnkey Retail Bundle (incl. 2× micro:bit V2)** | **~$90.00** | **~$55.50** | **~$36.80** |

*\*Injection molding tooling (2-cavity P20/H13 steel family mold for all 4 plastic parts) is a one-time NRE of ~$3,500–$5,500, breaking even around ~500–700 units.*

---

## 4. Regenerating Manufacturing Files After Any Design Edit

All KiCad PCBs, RS-274X Gerbers, Excellon drills, JLCPCB BOM/CPL CSVs, and binary STLs are generated deterministically from one script so footprints and Pick-and-Place coordinates can **never** drift out of sync:

```bash
python tools/generate_manufacturing.py
```

And every push to `main` / tag `v*` automatically builds and publishes **`beard-organ-manufacturing-pack.zip`** in GitHub Actions!
