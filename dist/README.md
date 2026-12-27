# Pre-Bundled Standalone Firmware (`dist/`)

Auto-generated single-file MicroPython builds (with `firmware/shared/midi_proto.py` inlined) ready to drag and drop into **[python.microbit.org](https://python.microbit.org/)** or flash via `uflash`/Thonny.

> **Do not hand-edit files in `dist/`** — edit [`firmware/`](../firmware/README.md) and run `python tools/bundle.py --all`.

## Contents
- `hat_standalone.py` — Full commented Hat Transmitter build (micro:bit #1).
- `receiver_standalone.py` — Full commented MIDI Receiver build (micro:bit #2).
- [`presets/`](presets/README.md) — Pre-configured standalone builds for each preset profile.
- [`compact/`](compact/README.md) — Tokenize-minified builds (`< 26 KB`) engineered to fit the ~28–30 KB BBC micro:bit V1 & V2 flash filesystem inside Universal `.hex` images.
