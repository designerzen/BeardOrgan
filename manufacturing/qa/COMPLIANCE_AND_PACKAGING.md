# Regulatory Compliance, Safety & Retail/School Packaging Spec

---

## 1. Regulatory & Certification Roadmap (CE / UKCA / FCC / IC / RoHS)

Because **Beard Organ** mounts **off-the-shelf, pre-certified BBC micro:bit V2 modules** without modifying their 2.4 GHz radio circuitry or antenna:

| Certification / Directive | Status & Requirements |
|---|---|
| **Radio Compliance (FCC Part 15.247 / CE RED / UKCA / IC / TELEC)** | Leverages BBC micro:bit's existing modular radio certification. Do **NOT** place metal lids or copper shielding over micro:bit #1 or #2 antennas. Include "Contains FCC ID / IC" reference on retail packaging when shipping micro:bits installed. |
| **EMC Unintentional Radiator (FCC Part 15B / EN 55032 / EN 55035)** | Required for commercial sale of the assembled Receiver + Hat Carrier PCBAs (~$2,000–$3,500 at an accredited test lab). Low 31.25 kHz MIDI baud rate and short traces make passing straightforward. |
| **RoHS 3 (EU 2015/863) & REACH** | Specify Lead-Free `SAC305` assembly, ENIG/LF-HASL PCB finish, and RoHS/REACH declarations from PCB, plastic, and cable-harness vendors. |
| **Child & School Safety (EN 71 / ASTM F963)** | Mandatory **15–25 N breakaway safety clip** on all chin straps (`BO-HAR-001` / `BO-HAR-002`); 3.0V AAA battery holder with screwed battery-cover lid for school kits; latex-free felt and skin-safe PETG/PA12 crown cradle. |
| **WEEE (EU / UK Recycling)** | Print crossed-out wheelie-bin symbol on Receiver underside label and retail box. |

---

## 2. Retail Single-Kit Packaging BOM (SKU: `BO-KIT-PRO-V2`)

**Outer Carton:** Custom printed E-flute corrugated mailer (`220 × 150 × 55 mm`, matte black w/ foil-accented logo & QR link to GitHub Pages Web App).

| Tray Slot | Item | Qty | Packaging Protection |
|---|---|---:|---|
| Slot A | Assembled Receiver Base Station (`BO-PCB-RX` + `BO-MEC-001/002` + micro:bit #2) | 1 | Anti-static pink PE bag |
| Slot B | Hat Carrier (`BO-PCB-HAT` + `BO-MEC-003` + micro:bit #1) + `BO-MEC-004` Battery Clip | 1 | Anti-static pink PE bag |
| Slot C | Switched 2×AAA Battery Pack (JST-PH) | 1 | Polybag (batteries packed separately per IATA!) |
| Slot D | `BO-HAR-001` Chin Switch + `BO-HAR-002` Velostat FSR Pad (w/ breakaway strap) | 1 ea | Zip polybag |
| Slot E | Micro-USB Data Cable (`1.5 m`) + 3.5mm TRS Type-A MIDI Patch Cable (`1.0 m`) | 1 ea | Velcro cable ties |
| Slot F | Fastener & Mounting Bag (M3 screws/washers, 4× rubber feet, 2× Velcro strips) | 1 | Small zip bag |
| Top Lid | **Printed A5 Quick-Start & Stage Pocket Cheat-Sheet Card** (300 gsm laminated) | 1 | Full-color double-sided |

---

## 3. School 4-Hat Classroom Pod Pack (SKU: `BO-EDU-POD4`)

Designed specifically for schools running [`docs/schools/TEACHER_GUIDE.md`](../../docs/schools/TEACHER_GUIDE.md):
- **1× Receiver Base Station** (pre-flashed with `beard-organ-receiver-harmoneasy-usb-universal.hex` for instant USB-MIDI into **HarmonEasy** / Chromebooks)
- **4× Color-Coded Hat Kits** (`Hat ID 0` Blue, `Hat ID 1` Green, `Hat ID 2` Yellow, `Hat ID 3` Red — pre-flashed to a matching Pod Radio Group!)
- **4× Wipe-Clean Forehead Headbands** + 4× Velcro Crown Cradles + 4× Switched 2×AAA Battery Packs
- **1× Stackable Plastic Classroom Storage Tote** + laminated **Teacher Radio Allocation & MIDI Explained Poster**!
