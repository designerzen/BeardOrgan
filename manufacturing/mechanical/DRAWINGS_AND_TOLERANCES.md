# Mechanical Drawings, Materials & Manufacturing Tolerances

All mechanical CAD source files (`.scad`) and ready-to-slice/fabricate binary meshes (`stl/*.stl`) live in `manufacturing/mechanical/`.

---

## 1. Part List & Dimensions

| Part Number | File | Envelope (mm) | Process Options | Recommended Material | Qty / Unit |
|---|---|---:|---|---|---:|
| `BO-MEC-001` | `stl/receiver_enclosure_base.stl` | `106.0 × 64.0 × 24.0` | MJF/SLS, FDM, Injection Molding | Matte Black ABS (UL94-V0) or Nylon PA12 | 1 |
| `BO-MEC-002` | `stl/receiver_enclosure_lid.stl` | `106.0 × 64.0 × 6.0` | MJF/SLS, FDM, Injection Molding | Matte Black ABS / PA12 (**Non-metallic!**) | 1 |
| `BO-MEC-003` | `stl/hat_crown_cradle.stl` | `76.0 × 44.0 × 6.0` | MJF/SLS, FDM, Injection Molding | Lightweight PETG, TPU 95A, or Nylon PA12 | 1 |
| `BO-MEC-004` | `stl/hat_battery_clip.stl` | `56.0 × 28.0 × 19.5` | MJF/SLS, FDM, Injection Molding | Nylon PA12 or PETG (flexible clip tongue) | 1 |

---

## 2. Critical Fit & Tolerance Requirements (GD&T)

- **General Linear Tolerance:**
  - Injection Molding / CNC: **`±0.15 mm`**
  - MJF / SLS (Nylon PA12): **`±0.25 mm`**
  - Production FDM (PETG / ABS, 0.2 mm layer height, ≥3 perimeters): **`±0.30 mm`**
- **Critical PCB Standoff Alignment (`BO-MEC-001`):**
  - 4× M3 boss centers at `(8.0, 8.0)`, `(98.0, 8.0)`, `(8.0, 56.0)`, `(98.0, 56.0)` mm (`±0.15 mm`) match `beard-organ-receiver-midi` (`98.0 × 56.0 mm` PCB, 4.0 mm corner inset).
  - Pilot holes `Ø4.0 mm × 4.5 mm` deep accept standard **M3 × 4.0 mm × OD 4.6 mm brass heat-set inserts** (or self-tapping M3 plastite screws for injection-molded production).
- **RF Antenna Keep-Out Rule (`BO-MEC-002`):**
  - **NEVER** fabricate `BO-MEC-002` (lid) from aluminum or apply conductive EMI paint over the micro:bit window—the 2.4 GHz PCB antenna on micro:bit #2 requires an RF-transparent dielectric lid for full 20 m stage range!
- **Injection Molding DFM Notes (Volume ≥ 500 pcs):**
  - Nominal wall thickness: **`2.4 mm`** uniform (prevents sink marks).
  - Draft angle: **`2.0°`** external, **`1.5°`** internal ribs/bosses.
  - Surface finish: **SPI C-2 / VDI 27** fine matte texture on exterior faces.
  - Optional clear acrylic (`1.5 mm` PMMA) dust lens snap-fit inside the `26 × 26 mm` LED matrix window.

---

## 3. Fasteners & Hardware Kit (Per Retail Unit)

| Qty | Hardware Item | Purpose |
|---:|---|---|
| 10 | M3 × 8 mm Pan-Head Machine Screw (Stainless or Nylon) | Secures micro:bit V1/V2 to Hat Carrier (5×) & Receiver PCB (5×) via the 5 large gold ring holes (`9.525 mm` exact pitch!) |
| 10 | M3 Hex Nut + M3 × 0.8 mm Nylon Washer | Clamps gold ring pads cleanly without scratching PCB solder mask |
| 4 | M3 × 4 mm Brass Heat-Set Insert + M3 × 6 mm Screw | Secures Receiver PCB inside `BO-MEC-001` |
| 4 | M3 × 10 mm Countersunk Screw | Secures Receiver Lid `BO-MEC-002` to Base |
| 4 | Stick-on Silicone Rubber Feet (`Ø8 × 2 mm`) | Anti-slip base for Receiver Stompbox on stage/synth racks |
| 2 | Hook-and-Loop Velcro Strips (`60 × 20 mm`, adhesive back) | Mounts `BO-MEC-003` Hat Crown Cradle inside the bowler hat |
