# Hat Transmitter Firmware (`firmware/hat/`)

Source code for **micro:bit #1** (mounted inside the hat): [`main.py`](main.py).

- **Inputs:** 3-axis accelerometer (Pitch → Octave `C2–C6`, Roll → Scale Note, Inertia → Velocity/Strikes/Drums), `Pin 0` (Digital Chin Switch / Velostat FSR / Piezo), V2 Microphone, LED Matrix Light Sensor, Buttons `A`/`B` & V2 Touch Logo.
- **Outputs:** 2.4 GHz radio framed MIDI packets (`RATE_2MBIT`, Group `202`, Channel `7`), 5×5 LED live HUD, optional `Pin 1` NeoPixel strip, optional V2 speaker preview.

To generate a single paste-ready file (inlining `midi_proto.py`), run `python tools/bundle.py --all` or use [`dist/hat_standalone.py`](../../dist/hat_standalone.py).
