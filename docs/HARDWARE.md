# Hardware Guide & Schematics — Beard Organ

This guide covers the complete electrical schematics, Bills of Materials (BOM), pinouts, MIDI electrical compliance (3.3V CA-033 vs buffered V1), and power considerations for both BBC micro:bit units.

---

## 1. Bowler hat transmitter (micro:bit #1)

[Check the crown layout](diagrams/hat-ergonomics-axes.svg) before cutting wire. The board sits level above the head and the battery pack rests at the rear sweatband.

![Hat Transmitter Schematic](diagrams/hat-schematic.svg)

### Pinout Summary (Hat micro:bit #1)

| micro:bit Pin | Direction | Function | Notes |
|---|---|---|---|
| **JST-PH (Top)** | Power In | **3.0V DC** from 2×AAA battery holder | Never exceed **3.6V**! Do not connect a raw 4.2V LiPo directly. |
| **P0** | Digital In / Analog In | **Primary Trigger Input** (`SW` or `FSR` or `Piezo`) | Uses internal `PULL_UP` in `SW` mode; analog `0–1023` in `FSR` mode. Leave unconnected for hands-free modes (`INR`, `AUT`, `MIC`, `OPT`). |
| **P1** | Digital Out (Optional) | **Brim NeoPixel Data** (1–3 WS2812B LEDs) | Use a `330 Ω` series data resistor and keep brightness ≤20% on AAA batteries. |
| **P2** | Reserved | Future external Mode/Octave button | Unconnected by default. |
| **3V** | Power Out | 3.0–3.3V pull-up supply for FSR divider / NeoPixel | Regulated when on USB; direct battery rail when on JST. |
| **GND** | Ground | Common return for switch / FSR / piezo / LED | Always tie sensor ground here. |

### Pin 0 Trigger Wiring Options (Pick One)

1. **Option A — Classic Digital Chin Switch (`TRIG_SWITCH`, Default)**
   - Wire a momentary Normally-Open (NO) switch, conductive fabric snap, or magnetic reed switch directly between **`P0`** and **`GND`**.
   - **No external resistors required** — firmware calls `pin0.read_digital()` then `pin0.set_pull(pin0.PULL_UP)`.
   - Pressed = `0V` (`LOW`), Released = `3.3V` (`HIGH`).
2. **Option B — Expressive Velostat / FSR Chin Pressure Pad (`TRIG_FSR`)**
   - Build a voltage divider: **`3V` → `10 kΩ` resistor → `P0` → Velostat/FSR pad → `GND`**.
   - Add an optional **`100 nF` ceramic capacitor** between `P0` and `GND` to suppress wire/contact noise.
   - Pressing the chin pad lowers resistance from `>1 MΩ` down to `~1 kΩ`, pulling `P0` voltage down (`FSR_ACTIVE_LOW = True`).
   - Pressure maps smoothly to **MIDI Velocity**, **Channel Aftertouch**, and **CC#11 Expression**!
3. **Option C — Piezo Disc Jaw-Clench / Hat-Tap Sensor (`TRIG_FSR`, `FSR_ACTIVE_LOW = False`)**
   - Connect a 20 mm brass piezo disc between **`P0`** and **`GND`**.
   - Connect a **`1 MΩ` bleed resistor** in parallel with the piezo.
   - **Mandatory protection:** Connect a **`3.3V` Zener diode** (e.g., `1N5226B` or `BZX55C3V3`) in parallel with the piezo — **cathode (banded end) to `P0`, anode to `GND`** — to clamp high-voltage piezo spikes and protect the micro:bit GPIO!
4. **Option D — Zero-Wiring Hands-Free**
   - Connect nothing to `P0`! Use **`INR` (Inertia Nod)**, **`AUT` (Tilt Deadzone)**, **`MIC` (V2 Microphone)**, or **`OPT` (Brim Light Sensor)**.

---

## 2. Receiver / MIDI Base Station (micro:bit #2)

![MIDI Receiver Schematic](diagrams/receiver-schematic.svg)

### Pinout Summary (Receiver micro:bit #2)

| micro:bit Pin | Direction | Function | Notes |
|---|---|---|---|
| **Micro-USB** | Power + Optional Data | **5V USB Power** (onboard regulator provides 3.3V) | Also carries 115,200 baud serial when `OUTPUT_MODE = "usb"`. |
| **P0** | UART TX (`31,250` baud) | **MIDI OUT Data Line** → `10 Ω` → DIN-5 **Pin 5** (or TRS **Tip**) | 8 data bits, no parity, 1 stop bit (`8-N-1`). |
| **P1** | Digital Out (Optional) | **MIDI Activity LED** → `220 Ω` → Green LED → `GND` | Flashes for 35 ms on every transmitted MIDI message. |
| **P2** | Digital In (Optional) | **External Panic Footswitch** → Momentary NO switch → `GND` | Internal `PULL_UP` enabled; sends All Notes Off + All Sound Off. |
| **3V** | Power Out | **MIDI Current Source** → `33 Ω` → DIN-5 **Pin 4** (or TRS **Ring**) | Supplies the 5 mA MIDI optocoupler current loop. |
| **GND** | Ground | **MIDI Shield** → DIN-5 **Pin 2** (or TRS **Sleeve**) | Connected on the MIDI OUT jack only (never ground-loop MIDI IN). |

---

### Understanding 3.3V MIDI Out (MIDI Association Spec CA-033)

Traditional 5V MIDI circuits use two `220 Ω` resistors. Because the BBC micro:bit runs at **3.3V**, using `220 Ω` resistors often starves the receiving synth's optocoupler LED of the 5 mA current it needs.

Per the official **MIDI 1.0 Electrical Specification Update (CA-033, 2014)** for 3.3V systems:
- **Pin 4 (+3.3V Source):** **`33 Ω`** resistor (`1/4W`, 5%)
- **Pin 5 (UART TX Sink):** **`10 Ω`** resistor (`1/4W`, 5%)
- **Pin 2 (Shield):** Direct to **`GND`**
- **Pins 1 & 3:** Not connected (`N.C.`)

#### When Should You Use Circuit B (74HC14 Buffered MIDI Out)?
- **BBC micro:bit V2** (`nRF52833`) drives standard CA-033 direct MIDI reliably into almost all modern synths, drum machines, and USB-MIDI interfaces.
- **BBC micro:bit V1** (`nRF51822`) defaults to `0.5 mA` GPIO drive strength. While many modern synths still trigger on direct drive, **vintage synths** (Roland Juno/DX7/Korg M1) and long MIDI cables (`>3 m`) need a true `5 mA` current sink.
- **Circuit B** inserts two cascaded Schmitt-trigger inverters from a cheap **`74HC14`** or **`74LVC2G14`** IC (powered from `3V` and `GND` with a `100 nF` decoupling capacitor) between `P0` and the `10 Ω` resistor. Two inversions preserve UART polarity while delivering up to **24 mA** drive and completely isolating the micro:bit pin from cable shorts! (Remember to tie all unused `74HC14` inputs to `GND`.)

---

### 5-Pin DIN Orientation Guide (Avoiding the #1 Wiring Mistake!)

Always verify the tiny molded numbers (`1`, `4`, `2`, `5`, `3`) on the plastic body of your DIN-5 jack.

```text
  FRONT / MATING FACE (looking into socket holes, notch at BOTTOM):
              (2) GND
         (4) 3V     (5) TX
     (1) NC             (3) NC
             [NOTCH]

  REAR / SOLDER-CUP SIDE (looking at solder lugs, notch at BOTTOM):
              (2) GND
         (5) TX     (4) 3V
     (3) NC             (1) NC
             [NOTCH]
```

> **Tip:** If your synth does not respond when you press **A + B** (Test Chord) on the Receiver, **swapping Pin 4 and Pin 5** fixes 90% of first-time DIY MIDI builds! Because MIDI inputs are opto-isolated with a protection diode, reversing Pins 4 and 5 temporarily will not damage your synth.

### 3.5mm TRS MIDI (Type-A vs Type-B)

Our schematic wires **TRS MIDI Type-A**, which is the official MIDI Association standard used by **Korg, Roland, Boss, Make Noise, Akai, and modern Eurorack**:
- **Tip** = Pin 5 (Data via `10 Ω` from `P0`)
- **Ring** = Pin 4 (+3.3V via `33 Ω` from `3V`)
- **Sleeve** = Pin 2 (`GND`)

*(Older Arturia / Novation / 1010music gear uses Type-B, which swaps Tip and Ring — use a Type-A-to-Type-B adapter or swap Tip/Ring if targeting exclusively Type-B gear.)*

---

## 3. Bill of Materials (BOM)

### Tier 1: Zero-Solder Starter Build (Hands-Free Hat + USB DAW Bridge)
| Qty | Part | Purpose | Approx. Cost |
|---:|---|---|---:|
| 2 | BBC micro:bit (**V2 recommended**, V1 works) | Hat Transmitter + Receiver | $36 |
| 1 | 2×AAA Battery Holder with JST-PH plug & switch | Hat power | $2 |
| 2 | AAA Alkaline or NiMH rechargeable batteries | Hat power (~15–20 hr) | $2 |
| 1 | Micro-USB data cable | Flash both boards + USB MIDI bridge | $3 |
| 1 | Bowler hat, flat support and hook-and-loop strips | Mounting | — |

### Tier 2: Standard Hardware MIDI + Chin Switch Build (Add to Tier 1)
| Qty | Part | Purpose | Approx. Cost |
|---:|---|---|---:|
| 1 | micro:bit Edge Breakout Board (or alligator clips / M3 bolts) | Clean connection to P0, P1, P2, 3V, GND | $4 |
| 1 | 5-Pin 180° DIN Female Socket **or** 3.5mm Stereo TRS Jack | Hardware MIDI Out port | $1.50 |
| 1 | `33 Ω` 1/4W resistor + `10 Ω` 1/4W resistor | CA-033 3.3V MIDI Out loop | $0.20 |
| 1 | Momentary tactile pushbutton or magnetic reed switch | Chin-strap trigger (`SW`) | $1.50 |
| 1 | 2-conductor flexible silicone wire (~60 cm) | Hat crown → chin strap | $1 |

### Tier 3: Expressive FSR + Stage-Grade Buffered Build (Optional Upgrades)
| Qty | Part | Purpose | Approx. Cost |
|---:|---|---|---:|
| 1 | Velostat sheet (4×4 cm) + copper foil tape **or** Interlink FSR 402 | Pressure-sensitive chin pad (Velocity + Aftertouch) | $4–$7 |
| 1 | `10 kΩ` 1/4W resistor + `100 nF` ceramic capacitor | FSR voltage divider + noise filter | $0.20 |
| 1 | `74HC14` DIP-14 IC + `100 nF` ceramic cap | Stage-grade buffered MIDI Out (recommended for V1) | $0.80 |
| 1 | 5 mm Green LED + `220 Ω` resistor | Receiver MIDI TX activity indicator | $0.30 |
| 1 | Momentary stomp switch or 6.35mm jack | Receiver hardware Panic footswitch (`P2`) | $3 |

---

## 4. Enclosure Layout, Hat Harness & Optional MIDI IN

![Enclosure, Harness and Optional MIDI IN](diagrams/enclosure-and-wiring-harness.svg)

- **Receiver Box Dimensions**: Fits comfortably inside a standard `110 × 65 × 35 mm` ABS/3D-printed enclosure (avoid all-metal lids over the micro:bit's 2.4 GHz PCB antenna!).
- **Optional Opto-Isolated MIDI IN (`6N138` / `H11L1`)**: Wire to Receiver `Pin 1` (`uart.init(..., tx=pin0, rx=pin1)`) if you want to merge an external keyboard or clock through the Beard Organ receiver. Leave MIDI IN Pin 2 unconnected to avoid ground loops.

---

## 5. Power Budget & micro:bit V1 vs V2 Comparison

- **Hat Unit Power Draw:** ~18–25 mA average (accelerometer + 2 Mbps radio bursts + dim 5×5 LED dot). On two fresh 1000 mAh AAA alkalines, expect **15–20+ hours** of playing time.
- **V1 vs V2 Compatibility:**

| Feature | micro:bit V1 | micro:bit V2 |
|---|---|---|
| Accelerometer (Pitch, Roll, Inertia) | Yes | Yes |
| 2.4 GHz Radio (`RATE_2MBIT`) | Yes | Yes |
| Chin Switch (`SW`) & FSR Pad (`FSR`) | Yes | Yes |
| Hands-Free `INR`, `AUT`, `OPT` Triggers | Yes | Yes |
| Breath / Voice Mic Trigger (`MIC`) | Skipped automatically | **Yes (Built-in MEMS Mic)** |
| Touch Logo Mute / Panic | Skipped automatically | **Yes (Capacitive Logo)** |
| MIDI OUT Drive Strength | Use **Circuit B (`74HC14`)** for best compatibility | Works with both **Circuit A (direct)** and **Circuit B** |
| Flash Space | Use `python tools/bundle.py --compact` if needed | Full `dist/*_standalone.py` fits easily |
