# Ensemble, DAW & Live Performance Guide — Beard Organ

Everything you need to take one hat—or an entire **multi-hat band**—from the workbench to a studio session or live stage.

---

## 1. Multi-Hat Band Setup (Up to 16 Hats → 1 Receiver)

All hats in an ensemble share the same radio channel (`RADIO_CHANNEL = 7`) and group (`RADIO_GROUP = 202`), while each hat carries a unique 4-bit `HAT_ID` (`0..15`).

### Recommended 4-Hat Ensemble Patch Sheet

| Hat | `HAT_ID` | MIDI Channel | Preset File | Suggested Synth / DAW Patch | Mode & Trigger |
|---|---|---|---|---|---|
| **Lead bowler** | `0` | Ch 1 (`0`) | `classic_beard_organ.json` | Church Organ / Saw Lead | `GAT` + Chin Switch (`SW`) |
| **Drone / bass** | `1` | Ch 2 (`1`) | `fsr_expressive_drone.json` | Analog Moog Bass / Organ Pedal | `DRN` + Velostat FSR (`FSR`) |
| **Chord pad** | `2` | Ch 3 (`2`) | `hands_free_beanie.json` | Warm Juno Pad / Rhodes | `CHD` or `LEG` + `AUT` |
| **Drums** | `3` | Ch 10 (`9`) | `headbang_drumkit.json` | 808 / Acoustic Drum Kit | `DRM` + Inertia (`INR`) |

For a level board in the bowler crown, set `MOUNT_ORIENTATION = "crown_up"` when adapting the upright `hands_free_beanie` preset.

### Configuring the Receiver for Multi-Hat Routing
In `firmware/receiver/main.py`:
```python
# Option A: Let each hat choose its own MIDI channel (default)
MAP_HAT_ID_TO_CHANNEL = False

# Option B: Force Hat 0->Ch1, Hat 1->Ch2, Hat 2->Ch3 (Drum Ch10 always kept!)
MAP_HAT_ID_TO_CHANNEL = True

# Option C: Explicit custom routing table
HAT_CHANNEL_MAP = {0: 0, 1: 1, 2: 2, 3: 9}
```
Each hat is independently tracked by the Receiver's **sequence deduplicator** and **2.5-second stuck-note watchdog**, so if one player's battery dies mid-song, ONLY that player's held notes are released while the rest of the band keeps playing uninterrupted!

---

## 2. DAW & Synth Mapping Recipes

### Ableton Live
1. Connect Receiver via USB-MIDI interface (DIN mode) or `tools/usb_midi_bridge.py` (`OUTPUT_MODE = "usb"`).
2. In **Settings → Link / Tempo / MIDI**, enable **Track** and **Remote** on the Beard Organ MIDI input.
3. Create MIDI tracks routed to **Channel 1** (Lead), **Channel 2** (Bass/Drone), **Channel 3** (Chords), and **Channel 10** (Drum Rack).
4. **Pro Tip for `CC` Mode**: Arm a hat in `CC` mode, enter MIDI Map Mode (`Ctrl/Cmd+M`), and map:
   - Tilt Left/Right (`CC#74`) → Auto Filter Frequency
   - Crane Neck Up/Down (`CC#1`) → Reverb Wet/Dry or Wavetable Position
   - Chin FSR Squeeze (`CC#11`) → Overdrive / Resonance

### VCV Rack / Eurorack (via TRS Type-A)
- Connect Receiver **3.5mm TRS Type-A** directly into a MIDI-to-CV module (Mutable Yarns, Befaco MIDI Thing, Expert Sleepers FH-2, or Korg SQ-1/Volca).
- Map Pitch CV → VCO 1V/Oct, Gate → ADSR, Velocity/Aftertouch → Filter Cutoff CV!

### Hardware Synths (Korg Volca / Minilogue / Roland Boutique / Organ)
- **Organ / Mono Lead**: Set glide/portamento to ~20–40 ms; play in `GAT` (with `GATE_ALLOW_SLIDE = True`) or `LEG` mode for vocal-like phrasing.
- **Plucked / FM / Piano**: Use `NOD` mode so head velocity shapes brightness and attack naturally.

---

## 3. Stage & Workshop Pre-Flight Checklist

1. **Fresh Batteries**: Load fresh 2×AAA alkaline (≥2.8V) or freshly charged NiMH (≥2.5V) in every hat. Carry spares!
2. **RF Channel Check**: If performing in a venue with heavy 2.4 GHz Wi-Fi congestion, pick a quiet channel in the guard bands—e.g. `RADIO_CHANNEL = 0` (`2400 MHz`), `RADIO_CHANNEL = 26` (`2426 MHz`), or `RADIO_CHANNEL = 80` (`2480 MHz`)—on **both** Hat and Receiver!
3. **Line-of-Sight Receiver**: Mount the Receiver base station above metal synth racks (not buried behind a steel amp cabinet). Range is **15–25 m** line-of-sight at `power = 6`.
4. **Test Chord Soundcheck**: Press **A + B** on the Receiver to verify synth audio and PA levels before performers step on stage.
5. **Posture Calibration**: Have each performer put on their hat, face naturally forward, and tap **A + B** on the hat to zero neutral `(0°, 0°)`.
6. **Panic Button Ready**: Keep the Receiver's **Button A** (or `P2` stomp footswitch) within reach for instant global All-Notes-Off.

---

## 4. Printable Pocket Stage Cheat-Sheet

```text
+----------------------------------------------------------------------+
|                BEARD ORGAN — STAGE POCKET CHEAT-SHEET                |
+-----------------------------------+----------------------------------+
| HAT (micro:bit #1)                | RECEIVER (micro:bit #2)          |
|  Short A  : Mode (8 modes)        |  Press A  : GLOBAL PANIC (!)     |
|  Short B  : Scale (7 scales)      |  Press B  : Octave Shift (0/+/-) |
|  Hold A   : Trigger (6 triggers)  |  Press A+B: C-E-G Test Chord (T) |
|  Hold B   : MIDI Ch (C1..C4)      |  Pin 2 SW : Foot Panic           |
|  A + B    : Calibrate + Panic     |  Row 4 LED: Live RSSI Link Bar   |
|  V2 Logo  : Mute / Unmute (X/O)   |  Top LEDs : Incoming Note Pitch  |
+-----------------------------------+----------------------------------+
| MODES: GAT Organ | LEG Theremin | NOD Strike | CHD Triad/7th         |
|        ARP Pulse | DRM Ch10 Kit | CC 3D FX   | DRN Pedal Drone       |
| TRIGS: SW Chin | FSR Pressure | INR Nod | AUT Tilt | MIC | OPT Brim  |
| SCALES: MAJ | MIN | PMA | PMI | BLU | DOR | CHR                      |
+----------------------------------------------------------------------+
```
