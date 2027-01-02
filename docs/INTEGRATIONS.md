# Integrations Guide — HarmonEasy (USB MIDI), DAWs, Creative Coding & Hardware

Because Beard Organ speaks standard **MIDI 1.0** over 5-Pin DIN, 3.5mm TRS Type-A, and **USB-Serial MIDI**, your wireless hat can control almost any music app, synthesizer, coding environment, or stage rig in the world.

![Ecosystem Integrations & HarmonEasy Signal Flow](diagrams/integrations-and-harmoneasy.svg)

---

## 1. Featured USB-MIDI Setup: Configured HarmonEasy (`designerzen/harmoneasy`)

**[HarmonEasy](https://github.com/designerzen/harmoneasy)** is an open-source real-time musical jamming and harmonization hub designed to let performers jam expressively and forward live harmonized MIDI straight into DAWs or synths—making it the **ideal USB-MIDI companion software for Beard Organ** (especially in classrooms, workshops, and live laptop rigs with zero soldering!).

We ship a pre-configured Beard Organ profile at [`integrations/harmoneasy/beard-organ-harmoneasy.json`](../integrations/harmoneasy/beard-organ-harmoneasy.json).

### Why Pair Beard Organ With HarmonEasy?
- **Zero-Solder USB-MIDI:** Plug Receiver micro:bit #2 straight into your laptop via USB—no DIN sockets or resistors needed.
- **Instant Real-Time Harmonization:** Even a single-note hat tilt in `GAT` or `LEG` mode can bloom into rich scale-locked harmonies, chords, and multi-layered synth voices inside HarmonEasy before routing out to your DAW.
- **Multi-Hat Ready:** Channel 1 (Lead Hat), Channel 2 (Drone/Bass Hat), Channel 3 (Chord Hat), and Channel 10 (Headbang Drumkit) map cleanly into HarmonEasy's multi-channel voices and downstream DAW tracks.

### Step-by-Step: Micro:bit USB MIDI → HarmonEasy → DAW

#### Step 1 — Flash Receiver micro:bit #2 for USB MIDI
Choose whichever USB serial transport fits your computer:

| Path | Firmware to Flash onto Receiver #2 | Best For |
|---|---|---|
| **Path A: Python Bridge (`OUTPUT_MODE = "usb"`)** | `beard-organ-receiver-usb-bridge-universal.hex` | Cross-platform Windows / macOS / Linux; resilient `0xAA` framing; works with Chrome WebSerial too! |
| **Path B: Raw Serial / Hairless (`OUTPUT_MODE = "usb_raw"`)** | `beard-organ-receiver-harmoneasy-usb-universal.hex` | Standard 115,200 baud raw MIDI serial stream compatible with **Hairless MIDI↔Serial** or direct serial-MIDI listeners. |

#### Step 2 — Bridge the micro:bit USB Serial Port to a Virtual MIDI Port
Because the BBC micro:bit exposes USB Serial (COM / `/dev/ttyACM*`) rather than native USB-MIDI class audio:

- **Option 1 (Recommended — Built-in Python Bridge):**
  ```bash
  pip install pyserial mido python-rtmidi
  python tools/usb_midi_bridge.py --list
  ```
  - **macOS / Linux** (creates virtual MIDI port automatically):
    ```bash
    # For OUTPUT_MODE="usb" (default framed):
    python tools/usb_midi_bridge.py --serial /dev/tty.usbmodem14202 --midi "Beard Organ" --virtual -v
    # For OUTPUT_MODE="usb_raw" (raw MIDI bytes):
    python tools/usb_midi_bridge.py --serial /dev/tty.usbmodem14202 --midi "Beard Organ" --virtual --raw -v
    ```
  - **Windows** (install free [loopMIDI](https://www.tobias-erichsen.de/software/loopmidi.html), create a port named `Beard Organ`, then run):
    ```powershell
    python tools/usb_midi_bridge.py --serial COM5 --midi "Beard Organ" -v
    ```
- **Option 2 (GUI Bridge — Hairless MIDI↔Serial):**
  Flash `beard-organ-receiver-harmoneasy-usb-universal.hex` (`OUTPUT_MODE = "usb_raw"`), open Hairless MIDI, set **Baud rate = `115200`**, pick your micro:bit COM/tty port as **Serial port**, and route **MIDI Out** to `Beard Organ` (loopMIDI / IAC Driver).
- **Option 3 (Zero Installs — Chrome/Edge WebSerial + WebMIDI):**
  Open [Beard Organ](https://designerzen.github.io/BeardOrgan/) and choose **Connect device → Connect USB micro:bit**. Choose **Find MIDI outputs** and select your virtual MIDI port.

#### Step 3 — Configure & Jam in HarmonEasy
1. Launch **HarmonEasy** (web or local dev build) and select **`Beard Organ`** as the **MIDI Input Device**.
2. Apply the channel and CC mappings from [`integrations/harmoneasy/beard-organ-harmoneasy.json`](../integrations/harmoneasy/beard-organ-harmoneasy.json):
   - **Channel 1 (`Hat 0`):** Enable HarmonEasy scale-lock + Triad/Octave harmonizer for lush organ/lead chords from simple left-right tilts!
   - **Channel 2 (`Hat 1`):** Pass-through mono bass / `DRN` organ pedal.
   - **Channel 3 (`Hat 2`):** Warm pad / chord voicings.
   - **Channel 10 (`Hat 3`):** Drum kit pass-through (`36` Kick, `38` Snare, `42/46` Hi-Hat, `49` Crash).
   - **CC Mappings:** `CC#74` → Filter Cutoff, `CC#1` → Mod/Vibrato, `CC#11` → Expression/Volume swell, `CC#64` → Sustain.
3. Press **Buttons A + B** on the Receiver micro:bit—you should immediately hear the `C4–E4–G4` test chord play and harmonize through HarmonEasy!
4. *(Optional)* Set HarmonEasy's **MIDI Output** to a second virtual MIDI bus (e.g., `HarmonEasy → DAW`) to record your harmonized hat jam directly into Ableton, Logic, GarageBand, or BandLab!

---

## 2. School Chromebooks & Browser-Only Music Tools (Zero Installs!)

For schools where students cannot install Python or desktop software:
1. Flash Receiver micro:bit #2 with `beard-organ-receiver-usb-bridge-universal.hex` (`OUTPUT_MODE = "usb"`).
2. Plug it into a **Chromebook** (or Windows/Mac running Chrome or Edge).
3. Open [Beard Organ](https://designerzen.github.io/BeardOrgan/) and choose **Connect device → Connect USB micro:bit**.
   - Choose **Organ**, **Piano**, **Lead** or **Pad**. Tilt the bowler and trigger a note.
   - Optionally mirrors incoming live hat notes out through **WebMIDI** to other open browser music studios like **BandLab for Education**, **WebSynths**, or **HarmonEasy**!

---

## 3. Integrating With DAWs (Recording & Production)

Once your Receiver is connected (either via USB-MIDI bridge/HarmonEasy OR via a standard USB-to-DIN MIDI interface):

| DAW | Platform | Setup Steps |
|---|---|---|
| **GarageBand / Logic Pro** | macOS | Automatically detects `Beard Organ` virtual MIDI / IAC Driver. Create a Software Instrument track (try *Vintage B3 Organ* or *Alchemy Synth*) and tilt away! |
| **Ableton Live** | Win / macOS | Preferences → Link/Tempo/MIDI → Enable **Track** + **Remote** on `Beard Organ` input. Create 4 MIDI tracks set to Channels 1, 2, 3, and 10 (Drum Rack) for multi-hat recording! |
| **BandLab for Education** | Browser / Chromebook | Open Mix Editor → Add Virtual Instrument → Enable WebMIDI input (`Beard Organ`). Free for schools! |
| **LMMS** *(Free & Open Source)* | Win / macOS / Linux | Add an instrument (TripleOscillator or ZynAddSubFX) → Gear icon → **MIDI → Input → Beard Organ**. |
| **FL Studio / Reaper** | Win / macOS | Enable `Beard Organ` in MIDI Settings; map `CC#74` (Roll) and `CC#1` (Pitch) to any plugin knob via MIDI Learn. |

---

## 4. Integrating With Creative Coding & Generative Visuals

### A. Sonic Pi (Live-Coded Music — Amazing for Schools!)
Paste this directly into **[Sonic Pi](https://sonic-pi.net/)** to turn your Beard Organ hat into a lush live-coded synthesizer with reverb and filter sweeps:

```ruby
# Beard Organ -> Sonic Pi Live Receiver
use_synth :prophet

# Track live CC#74 (Head Roll) for filter cutoff
set :cutoff, 90

live_loop :beard_cc do
  use_real_time
  cc, val = sync "/midi:*:1/control_change"
  set :cutoff, 50 + (val * 0.6) if cc == 74
end

live_loop :beard_notes do
  use_real_time
  note, vel = sync "/midi:*:1/note_on"
  if vel > 0
    with_fx :reverb, room: 0.7 do
      play note, amp: vel / 127.0, cutoff: get(:cutoff), release: 0.45
    end
  end
end

# Channel 10 Headbang Drumkit!
live_loop :beard_drums do
  use_real_time
  note, vel = sync "/midi:*:10/note_on"
  next if vel == 0
  amp = vel / 127.0
  case note
  when 36 then sample :bd_haus, amp: amp
  when 38 then sample :sn_dolf, amp: amp
  when 42 then sample :drum_cymbal_closed, amp: amp
  when 46 then sample :drum_cymbal_open, amp: amp
  when 49 then sample :drum_splash_hard, amp: amp
  else sample :drum_tom_mid_soft, amp: amp
  end
end
```

### B. Pure Data (Pd) & Max/MSP
- Use `[notein]` (outputs `pitch`, `velocity`, `channel`), `[ctlin]` (outputs `value`, `cc#`, `channel`), and `[touchin]` (FSR aftertouch).
- Great for building custom microtonal tunings, granular samplers, or vocal-formant filters controlled by head angle!

### C. TouchDesigner / Processing / p5.js (Visuals Controlled by Your Hat!)
- Switch the Hat to **`CC` Mode**:
  - **Head Roll (`CC#74`)** → Rotate 3D camera or shift color hue
  - **Neck Pitch (`CC#1`)** → Zoom / particle gravity
  - **Head Nod Inertia (`CC#11`)** → Trigger particle burst / strobe pulse!

---

## 5. Integrating With Hardware Synths, Eurorack & Non-Musical Gear

- **5-Pin DIN Synths & Digital Organs:** Connect Receiver `Pin 0` (`OUTPUT_MODE = "din"`) via [Schematic 2](diagrams/receiver-schematic.svg) (use Circuit B `74HC14` buffer for micro:bit V1 or vintage synths). Works completely standalone with zero computer!
- **3.5mm TRS Type-A Gear (Korg Volca, Roland Aira Compact, Make Noise, Boss):** Wire Tip = Pin 5 (`10 Ω` from `P0`), Ring = Pin 4 (`33 Ω` from `3V`), Sleeve = `GND`.
- **Eurorack Modular Synths:** Plug Receiver TRS-A or DIN-5 into a MIDI-to-CV converter (Mutable Yarns, Befaco MIDI Thing, Expert Sleepers FH-2) to drive analog oscillators (`1V/Oct`), envelopes (`Gate`), and filters (`Velocity / CC#74`).
- **Stage Lighting (MIDI-to-DMX):** Connect to QLC+, Chamsys, or an Enttec DMX controller—tilt your hat left/right in `CC` mode to sweep moving-head spotlights across the stage, or nod to trigger blackout/strobe cues!
- **OBS Studio / Streaming:** Use the free `obs-midi` plugin so a quick nod or chin-switch tap switches camera angles or fires soundboard stingers completely hands-free!
