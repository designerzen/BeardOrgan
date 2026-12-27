# MIDI Receiver Base Station Firmware (`firmware/receiver/`)

Source code for **micro:bit #2** (plugged into your synth, Eurorack, or USB computer): [`main.py`](main.py).

- **Radio RX:** Validates `0xB0` magic + XOR checksum, deduplicates 2× Note Off packets, tracks per-hat active notes (`HAT_ID 0..15`), and runs a **2.5s Watchdog** to prevent stuck notes.
- **MIDI Outputs (`OUTPUT_MODE`):**
  - `"din"` — 31,250 baud 8-N-1 UART on `Pin 0` (5-Pin DIN / 3.5mm TRS Type-A)
  - `"usb"` — 115,200 baud `0xAA`-framed USB-Serial (for `tools/usb_midi_bridge.py` & Chrome WebSerial)
  - `"usb_raw"` — 115,200 baud raw USB-Serial MIDI (for HarmonEasy / Hairless MIDI)
- **Controls:** Button `A` / `Pin 2` = Global Panic; Button `B` = Octave Transpose; `A + B` = C-E-G MIDI test chord; `Pin 1` = MIDI TX LED.
