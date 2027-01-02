[![Beard Organ · A wireless MIDI bowler hat](web/beard-organ.svg)](https://designerzen.github.io/BeardOrgan/)

# Beard Organ

**Play a bowler hat by moving your head.** Tilt left or right to choose a note. Look up or down to change octaves. Press the chin switch to play, or choose a hands-free mode.

[Play the demo](https://designerzen.github.io/BeardOrgan/) · [Build a bowler](docs/BUILD_AND_SETUP.md) · [Download firmware](https://designerzen.github.io/BeardOrgan/#downloads) · [Teach a class](docs/schools/TEACHER_GUIDE.md)

<a href="https://designerzen.com/">designerzen.com</a> &nbsp; · &nbsp; <a href="https://awesomething.co.uk/"><img src="web/awesomething-logo.svg" width="24" height="24" align="absmiddle" alt="" /> Awesomething</a>

## How it works

1. A micro:bit in the rounded crown reads the tilt of the bowler and sends MIDI messages by radio.
2. A second micro:bit passes those messages to a computer over USB serial or to a synth over a MIDI cable.

In the [browser demo](https://designerzen.github.io/BeardOrgan/), drag the bowler to play. Choose **Organ**, **Piano**, **Lead** or **Pad** to change the sound. You can try all eight modes without a micro:bit.

![Bowler transmitter, radio link, receiver and MIDI outputs](docs/diagrams/system-architecture.svg)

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

## Set up the two boards

1. Open [Downloads](https://designerzen.github.io/BeardOrgan/#downloads) and choose **Bowler hat**. For the second board, choose **Receiver for computers** or **Receiver for MIDI synths**.
2. Connect each micro:bit by USB and copy its own Universal HEX file to its `MICROBIT` drive.
3. Follow the [mounting and calibration guide](docs/BUILD_AND_SETUP.md). For browser audio, plug in the USB receiver and choose **Connect device → Connect USB micro:bit** in the demo.

For a custom setup, open **Customise MicroPython source** under Downloads or use the [Python editor](https://python.microbit.org/) with the [hat](dist/hat_standalone.py) and [receiver](dist/receiver_standalone.py) scripts.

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
| [Build, Calibration & Setup Guide](docs/BUILD_AND_SETUP.md) | Bowler crown mounting, alternative headwear, calibration and USB setup |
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
| [`.github/workflows/artifacts.yml`](.github/workflows/artifacts.yml) | Push to `master` or `main`, `v*` tags, manual | Compiles **Universal `.hex` (V1+V2)** & **V2 `.hex`** binaries via `@microbit/microbit-fs`, exports 2× High-DPI PNG schematics, builds `beard-organ-complete.zip` + `SHA256SUMS.txt`, uploads 4 Actions artifacts, and publishes **GitHub Releases** on `v*` tags |
| [`.github/workflows/pages.yml`](.github/workflows/pages.yml) | Push to `master` or `main`, releases, manual | Builds firmware + stages `web/` + diagrams + live artifact downloads into `_site/` and deploys directly to **GitHub Pages** |

> **Enabling GitHub Pages:** In your repository's **Settings → Pages**, set **Source** to **GitHub Actions**. Pushing to `master` or `main` will automatically deploy the interactive simulator, schematics explorer, and `.hex` download hub!

---

## Repository Structure

Every directory contains its own `README.md` documenting its purpose and contents:

```text
beard-organ/
├── .github/workflows/             # CI tests, Universal .hex & manufacturing artifacts, Releases, Pages
├── firmware/
│   ├── shared/midi_proto.py       # Shared MIDI builders, scales, chords, GM presets & radio framing
│   ├── hat/main.py                # Hat transmitter firmware (8 modes, 6 triggers, NeoPixel, V2 audio)
│   ├── receiver/main.py           # MIDI receiver firmware (DIN/TRS/USB, Watchdog, Panic, multi-hat)
│   └── presets/*.json             # 6 ready-to-build hat & receiver preset profiles
├── dist/                          # Generated standalone, preset & V1-compact MicroPython bundles
├── docs/                          # MIDI Explained, Hardware, Modes, Build, Integrations, Schools + 8 SVGs
├── integrations/
│   └── harmoneasy/                # Configured HarmonEasy USB-MIDI profile (beard-organ-harmoneasy.json)
├── manufacturing/                 # Factory-ready KiCad 8 PCBs, JLCPCB Gerbers/BOM/CPL, STLs, SCAD, QC SOP
├── web/                           # Bowler demo, firmware configurator and SVG artwork
├── tools/                         # Bundler, Universal .hex compiler, artifact packager, USB-MIDI bridge
├── tests/                         # End-to-end test suite (firmware, manufacturing & repo hygiene)
└── legacy/                        # Archived early MicroPython & MakeCode prototypes
```

---

## Local Build & Verification Commands

```bash
python tools/brand_diagrams.py --check    # Check the banner and diagram headers
python tools/bundle.py --all              # Build standalone, V1-compact & all preset .py files
python -m unittest discover -s tests -v   # Run full end-to-end test suite
npm install && npm run build:hex          # Compile real micro:bit Universal (.hex V1+V2) binaries
python tools/build_artifacts.py           # Build artifacts/, manifest.json, ZIP & _site/
```
