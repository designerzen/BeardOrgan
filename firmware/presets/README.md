# Firmware Configuration Presets (`firmware/presets/`)

JSON override profiles compiled automatically by `python tools/bundle.py --all` and GitHub Actions into ready-to-flash `.py` and Universal `.hex` builds.

| Preset | Target | Description |
|---|---|---|
| `classic_beard_organ.json` | Hat | Chin-switch `SW`, Classic `GAT` organ mode, Major scale, GM Organ program |
| `hands_free_beanie.json` | Hat | Zero-wiring `front_vertical` mount, continuous `LEG` mode, Minor Pentatonic |
| `headbang_drumkit.json` | Hat | Directional inertial `DRM` kit on MIDI Channel 10 |
| `fsr_expressive_drone.json` | Hat | Velostat `FSR` pressure pad, `DRN` pedal drone mode, Brim NeoPixels enabled |
| `receiver_usb_bridge.json` | Receiver | `OUTPUT_MODE="usb"` (`0xAA`-framed 115,200 baud for bridge & WebSerial) |
| `receiver_harmoneasy_usb.json` | Receiver | `OUTPUT_MODE="usb_raw"` (raw 115,200 baud USB-Serial MIDI for HarmonEasy / Hairless) |
