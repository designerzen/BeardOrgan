# Production MicroPython Firmware (`firmware/`)

Modular source code for both BBC micro:bit V1 and V2 units.

## Subdirectories
- [`shared/`](shared/README.md) — Shared MIDI 1.0 builders, 7 scales, diatonic chords, GM presets, and XOR-checksummed radio framing (`midi_proto.py`).
- [`hat/`](hat/README.md) — Hat Transmitter firmware (`main.py`): 8 control modes, 6 trigger mechanisms, hysteresis pitch/roll quantizers, NeoPixel & V2 speaker extras.
- [`receiver/`](receiver/README.md) — MIDI Receiver Base Station firmware (`main.py`): DIN-5/TRS-A 31,250 baud MIDI, USB-Serial (`usb` & `usb_raw` for HarmonEasy), sequence deduplication, and 2.5s stuck-note watchdog.
- [`presets/`](presets/README.md) — JSON configuration profiles compiled into ready-to-flash `.py` and `.hex` variants.

## Building Single-File Bundles
```bash
python tools/bundle.py --all
```
