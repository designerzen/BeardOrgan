# Build, Packaging & Bridge Tools (`tools/`)

Zero-bloat automation scripts used both locally and inside GitHub Actions:

| Script | Purpose |
|---|---|
| `bundle.py` | Inlines `midi_proto.py` into single-file `dist/` builds, applies `firmware/presets/*.json`, and runs safe `tokenize`-based flash minification (`--all`). |
| `build_hex.mjs` | Compiles real drag-and-drop BBC micro:bit **Universal `.hex` (V1+V2)** and **V2 `.hex`** firmware images using `@microbit/microbit-fs`. |
| `generate_manufacturing.py` | Single-source deterministic generator for KiCad 8 PCBs, RS-274X Gerbers, Excellon `.drl`, JLCPCB BOM/CPL CSVs, and binary STLs. |
| `build_artifacts.py` | Runs all generators, creates `artifacts/manifest.json`, `SHA256SUMS.txt`, `beard-organ-complete.zip`, `beard-organ-manufacturing-pack.zip`, and stages `_site/` for GitHub Pages. |
| `usb_midi_bridge.py` | Desktop USB-Serial → Virtual MIDI bridge (`--raw` for HarmonEasy/Hairless `usb_raw`, default `0xAA`-framed for `usb`). |
