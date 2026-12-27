# Beard Organ — Wireless Musical Hat MIDI Instrument

Turn any hat into a wireless, motion-controlled MIDI musical instrument using **two BBC micro:bit boards** (compatible with both **V1 and V2**), complete with an **interactive WebAudio/WebMIDI Hat Simulator**, **in-browser Firmware Configurator**, **6 publication-grade SVG schematics**, and automated **GitHub Actions CI, Universal `.hex` artifacts, Releases, and GitHub Pages deployment**.

1. **Hat Unit (micro:bit #1)** — Mounted inside the hat. Reads head posture and inertia:
   - **Craning neck Up / tucking chin Down (Pitch)** → changes **Octave** (`C2`–`C6`)
   - **Tilting head Left / Right (Roll)** → selects **Note** within the active musical scale
   - **Inertia & Nods (Acceleration / Jerk)** → controls **Velocity**, **Percussive Strikes**, **Headbang Drums**, and **Expression**
   - **6 Pluggable Trigger Mechanisms** — Classic **chin-controlled switch ("chinterface")**, expressive **Velostat/FSR chin pressure pad** (Velocity + Aftertouch + CC#11), contactless **magnetic beard reed**, **temple jaw-clench piezo**, **hands-free inertia nod**, **auto-deadzone legato**, **micro:bit V2 breath/voice mic**, and **optical brim shadow**.
2. **Receiver / MIDI Base Station (micro:bit #2)** — Sits next to your synth, organ, Eurorack, or DAW. Receives checksum-verified 2.4 GHz radio packets (`< 2 ms` latency) and outputs standard **31,250 baud MIDI** to a **5-Pin DIN** or **3.5mm TRS Type-A** MIDI port—or via **USB-Serial** to any DAW with zero soldering!

![System Architecture](docs/diagrams/system-architecture.svg)

---

## Key Features

- **8 Playable Control Modes** (`Button A` on Hat):
  - `GAT` — Classic chin-switch / trigger-gated organ (legato slide or locked-pitch vibrato)
  - `LEG` — Hands-free continuous theremin-style synth (neutral center = silence, chin switch = Hold + Mod vibrato)
  - `NOD` — Tilt to aim your note, snap/nod sharply to strike with dynamic velocity (chin switch = Sustain CC#64)
  - `CHD` — Diatonic chords (3-note triads, blooming to 7ths on energetic nod or firm FSR pressure)
  - `ARP` — Rhythmic up-down arpeggiator whose speed responds live to neck pitch
  - `DRM` — Directional Headbang Drumkit on MIDI Channel 10 (Kick, Snare, Open/Closed Hi-Hat, Crash, Toms)
  - `CC` — Wireless 3D MIDI expression controller (Filter Cutoff CC#74, Mod CC#1, Expression CC#11, Sustain CC#64)
  - `DRN` — Organ pedal-point drone: trigger latches a sustained bass root while head tilt plays lead melody above it!
- **6 Built-In Trigger Mechanisms** (`Hold Button A`): `SW` (Chin Switch / Reed), `FSR` (Velostat Pressure / Piezo), `INR` (Inertia Nod), `AUT` (Tilt Deadzone), `MIC` (V2 Breath/Voice), `OPT` (Optical Brim Shadow).
- **7 Musical Scales** (`Button B`): Major, Natural Minor, Major Pentatonic, Minor Pentatonic, Blues, Dorian, Chromatic.
- **Extras**: Optional `Pin 1` **NeoPixel brim lighting** (`ENABLE_NEOPIXEL = True`), **micro:bit V2 built-in speaker preview** (`ENABLE_LOCAL_AUDIO = True`), boot **GM Program Change**, and **16-hat ensemble** support!
- **Stage-Safe RF & Anti-Stuck-Note Design**:
  - EMA low-pass angle filter + **Hysteresis Quantizer** eliminates boundary note jitter.
  - Framed binary packets with **XOR checksum** and **sequence deduplication**.
  - **2× redundant Note Off** + **2.5-second Receiver Watchdog** automatically clears held notes if a hat walks out of range or loses power.

---

## Quick Start (3 Ways to Flash)

1. **Drag-and-Drop Universal `.hex` (Zero Tools — GitHub Actions Artifact / Release)**
   Download `beard-organ-hat-universal.hex` and `beard-organ-receiver-universal.hex` from **GitHub Releases** or the **GitHub Pages site**, then drag each `.hex` straight onto its `MICROBIT` USB drive!
2. **Browser Editor (`python.microbit.org`)**
   Drag [`dist/hat_standalone.py`](dist/hat_standalone.py) onto [python.microbit.org](https://python.microbit.org/) and flash micro:bit #1; drag [`dist/receiver_standalone.py`](dist/receiver_standalone.py) and flash micro:bit #2.
3. **Interactive Web Configurator & Simulator (`web/`)**
   Customize Hat ID, Mount Orientation, Mode, Trigger, Radio Group, and MIDI output in your browser—and play the live WebAudio/WebMIDI Hat Simulator before wiring a single resistor!

---

## Documentation, School Curriculum & Schematics

| Guide / Schematic | What It Covers |
|---|---|
| [MIDI Explained From Scratch](docs/MIDI_EXPLAINED.md) | Visual beginner guide: why MIDI ≠ audio, status/note/velocity bytes, channels, CC#, DIN vs USB-Serial |
| [Integrations & HarmonEasy USB-MIDI](docs/INTEGRATIONS.md) | Configured **HarmonEasy** USB-MIDI hub (`beard-organ-harmoneasy.json`), Chromebooks/WebSerial, DAWs, Sonic Pi, Eurorack, DMX |
| [School Teacher Guide](docs/schools/TEACHER_GUIDE.md) | 3 full lesson plans (ages 9–18), classroom radio pod allocation, hygiene/accessibility, rubric |
| [Student Lab Worksheet](docs/schools/STUDENT_WORKSHEET.md) | Printable accelerometer, MIDI byte decoding puzzles (w/ answer key), DIY trigger & band log |
| [Classroom Kit Checklist](docs/schools/CLASSROOM_KIT_CHECKLIST.md) | 24-student pod kit sizing, pre-flashing workflow, 30-second classroom troubleshooting |
| [Hardware & Schematics Guide](docs/HARDWARE.md) | Full BOMs, pinout tables, CA-033 3.3V & 74HC14 buffered MIDI Out, DIN-5/TRS-A, MIDI IN, enclosure |
| [Trigger Mechanisms & Control Modes](docs/MECHANISMS_AND_MODES.md) | All 6 trigger mechanisms, mechanical builds, all 8 control modes, scales, button cheat-sheet |
| [Build, Calibration & Setup Guide](docs/BUILD_AND_SETUP.md) | Mounting in top hats/caps/beanies, flashing, calibration, USB-MIDI DAW bridge |
| [Ensemble & Live Performance Guide](docs/ENSEMBLE_AND_PERFORMANCE.md) | 4-hat band patch sheet, Ableton/VCV/Eurorack recipes, stage RF planning, printable pocket card |
| [Troubleshooting & Test Points](docs/TROUBLESHOOTING.md) | Fault isolation tree, multimeter voltage test points, radio/trigger/USB diagnostics |
| [Radio & MIDI Protocol Spec](docs/PROTOCOL.md) | Binary framing, XOR checksum, deduplication, watchdog failsafe, USB-Serial framing |
| [All 8 SVG Schematics & Posters](docs/diagrams/) | System Architecture, MIDI Explained, HarmonEasy Integrations, Hat & Receiver Schematics, Ergonomics, 6 Triggers, Enclosure/Harness |
| [Factory Manufacturing Pack (`manufacturing/`)](manufacturing/README_RFQ.md) | Ready-to-fab KiCad 8 PCBs, JLCPCB RS-274X Gerbers + BOM/CPL (LCSC C-codes), OpenSCAD + Binary STLs, Cable Harness Drawing, EoL QC SOP & Fixture, Compliance/Packaging |

---

## GitHub Actions (Web & Artifacts)

| Workflow | Trigger | What It Produces |
|---|---|---|
| [`.github/workflows/ci.yml`](.github/workflows/ci.yml) | Every push & PR | Runs Python 3.11 & 3.12 test matrix, bundles all presets, validates SVGs/JSON/JS/Python syntax, checks SHA-256 manifest |
| [`.github/workflows/artifacts.yml`](.github/workflows/artifacts.yml) | Push to `main`, `v*` tags, manual | Compiles **Universal `.hex` (V1+V2)** & **V2 `.hex`** binaries via `@microbit/microbit-fs`, exports 2× High-DPI PNG schematics, builds `beard-organ-complete.zip` + `SHA256SUMS.txt`, uploads 4 Actions artifacts, and publishes **GitHub Releases** on `v*` tags |
| [`.github/workflows/pages.yml`](.github/workflows/pages.yml) | Push to `main`, releases, manual | Builds firmware + stages `web/` + diagrams + live artifact downloads into `_site/` and deploys directly to **GitHub Pages** |

> **Enabling GitHub Pages:** In your repository's **Settings → Pages**, set **Source** to **GitHub Actions**. Pushing to `main` will automatically deploy the interactive simulator, schematics explorer, and `.hex` download hub!

---

## Repository Structure

```text
beard-organ/
├── .github/workflows/
│   ├── ci.yml                     # Automated test suite, syntax & SVG/preset validation
│   ├── artifacts.yml              # Universal .hex compiler, PNG schematics, ZIP & Releases
│   └── pages.yml                  # Interactive Web App + downloads deployment to GitHub Pages
├── firmware/
│   ├── shared/midi_proto.py       # Shared MIDI builders, scales, chords, GM presets & radio framing
│   ├── hat/main.py                # Hat transmitter firmware (8 modes, 6 triggers, NeoPixel, V2 audio)
│   ├── receiver/main.py           # MIDI receiver firmware (DIN/TRS/USB, Watchdog, Panic, multi-hat)
│   └── presets/*.json             # 5 ready-to-build hat & receiver preset profiles
├── web/                           # Interactive WebAudio/WebMIDI Hat Simulator, Configurator & BOM site
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── dist/                          # Generated standalone & preset MicroPython bundles
├── tools/
│   ├── bundle.py                  # Standalone, V1-compact & preset Python bundler
│   ├── build_hex.mjs              # Universal (V1+V2) & V2 .hex compiler (@microbit/microbit-fs)
│   ├── build_artifacts.py         # Stages artifacts/, manifest.json, SHA256SUMS, ZIP & _site/
│   └── usb_midi_bridge.py         # Desktop USB-Serial -> Virtual MIDI bridge for DAWs
├── tests/
│   └── test_beard_organ.py        # End-to-end automated test suite (micro:bit hardware mock)
├── docs/                          # Hardware, Modes, Build, Ensemble, Troubleshooting, Protocol + 6 SVGs
└── (*.py, projects/)              # Original early Beard Organ MicroPython & MakeCode prototypes
```

---

## Local Build & Verification Commands

```bash
python tools/bundle.py --all              # Build standalone, V1-compact & all preset .py files
python -m unittest discover -s tests -v   # Run full end-to-end test suite
npm install && npm run build:hex          # Compile real micro:bit Universal (.hex V1+V2) binaries
python tools/build_artifacts.py           # Build artifacts/, manifest.json, ZIP & _site/
```
