# Cable Harness & Chin-Sensor Assembly Specification

This specification is written for **wire-harness** and **wearable soft-goods** manufacturers producing plug-and-play sensor harnesses that mate directly to **`J1` (JST-PH 2-pin)** and **`J2` (JST-PH 3-pin)** on the `beard-organ-hat-carrier` PCB.

![Harness Manufacturing Blueprint](harness-drawing.svg)

---

## 1. Standard Harness SKUs

### SKU `BO-HAR-001` — Classic Digital Chin-Switch Strap (`TRIG: SW`)
- **Connector (End A):** Genuine JST **PHR-2** (2-pin, `2.0 mm` pitch) housing with SPH-002T-P0.5S crimp contacts.
  - Pin 1 (Red / Blue): `P0` Signal
  - Pin 2 (Black): `GND`
- **Cable:** `450 mm ± 10 mm` ultra-flexible **26 AWG stranded silicone wire** (2-core twisted pair, black outer PVC/silicone jacket `OD ≤ 2.4 mm`, 30+ strands tinned copper for high flex life).
- **End B (Chin Actuator):** Sealed low-force (`120 gf`) 12 × 12 mm tactile dome pushbutton (IP54 splash-resistant, rated ≥100,000 cycles) soldered to End B with `15 mm` adhesive-lined dual-wall heat-shrink strain relief, encased in a `55 × 24 mm` soft hypoallergenic black felt chin-pad sleeve with adjustable elastic strap loops.
- **Electrical Test:** Open circuit `> 10 MΩ` at rest; `< 2 Ω` when pressed (`150 gf`); Hi-Pot/Insulation clean; `15 N` pull test on JST-PH crimps and switch solder joints.

### SKU `BO-HAR-002` — Expressive Velostat FSR Chin Pressure Pad (`TRIG: FSR`)
- **Connector (End A):** JST **PHR-2** (`2.0 mm` pitch, Pin 1 = Electrode A / `P0`, Pin 2 = Electrode B / `GND`).
- **Cable:** `450 mm ± 10 mm`, 26 AWG ultra-flex silicone twisted pair.
- **End B (Velostat Pressure Sandwich — `40 × 20 mm` active zone):**
  1. Top protective layer: `2.0 mm` soft hypoallergenic felt (`55 × 28 mm`, stitched perimeter)
  2. Electrode A: `35 × 15 mm` conductive nickel-copper fabric or 0.05 mm copper foil with conductive acrylic adhesive (soldered/crimped lead + Kapton tape insulation)
  3. Piezoresistive core: **`42 × 22 mm` 3M Velostat (4 mil / 0.1 mm carbon-impregnated polyolefin)** — must overhang electrodes by `≥ 3 mm` on all 4 sides to prevent edge shorts!
  4. Electrode B: `35 × 15 mm` conductive fabric / copper foil
  5. Bottom backing: `2.0 mm` felt chin-strap backing with elastic buckle loops
- **Electrical QC Spec:**
  - Unloaded resting resistance: **`> 100 kΩ`** (guarantees clean `OFF` below `FSR_OFF_THRESH`)
  - Loaded resistance under `500 gf` flat finger/chin press: **`1.5 kΩ – 12 kΩ`** (smooth monotonic drop!)
  - Zero dead shorts (`< 100 Ω`) under `2 kgf` squeeze.

### SKU `BO-HAR-003` — Temple-Flex Piezo Jaw-Clench Harness (`TRIG: FSR`, `FSR_ACTIVE_LOW=False`)
- **Connector (End A):** JST **PHR-2** (Pin 1 = Piezo Ceramic Center / `P0`, Pin 2 = Brass Rim / `GND`).
- **Cable:** `220 mm ± 10 mm` 26 AWG shielded/twisted silicone wire (routes from crown to inside sweatband at temple).
- **End B:** `20 mm` resonant brass piezo transducer encapsulated in `1.0 mm` flexible clear silicone potting with peel-and-stick 3M 300LSE adhesive backing. *(Note: Over-voltage protection `D1` 3.3V Zener + `R2` 1 MΩ bleed are already populated on the `hat-carrier` PCB!)*

### SKU `BO-HAR-004` — Optional Brim Status NeoPixel Strip (`J2`)
- **Connector (End A):** JST **PHR-3** (3-pin, `2.0 mm` pitch: Pin 1 = `3V` Red, Pin 2 = `DIN` Green, Pin 3 = `GND` Black).
- **Cable:** `160 mm ± 10 mm`, 26 AWG 3-core silicone ribbon.
- **End B:** Flexible black FPC strip carrying **3× WS2812B-2020** RGB LEDs (`10 mm` pitch, silicone IP65 sleeve, 3M backing). *(330 Ω series resistor `R3` and 100 µF bulk cap `C2` are on the `hat-carrier` PCB.)*

---

## 2. Mechanical & Safety Compliance for Wearable Harnesses
- All chin-strap elastics must include a **breakaway safety clip** (releases cleanly at `15–25 N` tension) for child & school classroom safety (EN 71 / ASTM F963).
- All exposed fabrics and adhesives must be **RoHS / REACH / OEKO-TEX** skin-contact compliant and latex-free.
