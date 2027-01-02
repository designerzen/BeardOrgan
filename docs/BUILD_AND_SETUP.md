# Build, Flashing & Setup Instructions — Beard Organ

The Beard Organ is a bowler hat with a micro:bit inside its rounded crown. A second micro:bit receives its radio messages. [Try the demo](https://designerzen.github.io/BeardOrgan/) to hear how your movements map to notes.

---

## Step 1: Flash the Firmware

You do **not** need a local toolchain to flash the micro:bits—pre-bundled single-file scripts are ready in `dist/`.

### Method A: Browser (Easiest — python.microbit.org)
1. Plug **micro:bit #1 (Hat)** into your computer via micro-USB.
2. Open **[https://python.microbit.org/](https://python.microbit.org/)**.
3. Drag and drop [`dist/hat_standalone.py`](../dist/hat_standalone.py) onto the editor window (or copy-paste its contents).
4. *(Optional)* Edit the `USER CONFIGURATION` section at the top if you want a custom `MOUNT_ORIENTATION`, `DEFAULT_MODE`, `DEFAULT_TRIGGER`, or `HAT_ID`.
5. Click **Send to micro:bit** (WebUSB) or **Save** (`.hex` file copied to the `MICROBIT` USB drive).
6. Unplug micro:bit #1, plug in **micro:bit #2 (Receiver)**, drag in [`dist/receiver_standalone.py`](../dist/receiver_standalone.py), and flash it the same way!

> **Using micro:bit V1?** If the V1 editor reports the script is too large, run `python tools/bundle.py --compact` to strip comments and blank lines before flashing.

### Method B: Command Line (`uflash`) or Thonny
```bash
# Optional: rebuild standalone files after editing firmware/
python tools/bundle.py

# Flash via uflash (pip install uflash)
uflash dist/hat_standalone.py
# Swap micro:bits, then:
uflash dist/receiver_standalone.py
```

---

## Step 2: Test Your MIDI Output (Before Mounting in the Hat!)

### Path 1: Hardware Synth / MIDI Interface (5-Pin DIN or 3.5mm TRS)
1. Wire the Receiver micro:bit #2 per [Schematic 2](diagrams/receiver-schematic.svg):
   - Minimal build (V2 / modern synths): `3V → 33 Ω → DIN Pin 4`, `P0 → 10 Ω → DIN Pin 5`, `GND → DIN Pin 2`.
   - Stage build (V1 / vintage synths): add the `74HC14` dual-inverter buffer on `P0`.
2. Plug a standard MIDI cable from the Receiver into your synth's **MIDI IN** (set synth to **MIDI Channel 1**).
3. Power Receiver micro:bit #2 via USB. You should see the target icon briefly on the LED matrix.
4. **Press Buttons A + B together on the Receiver.**
   - You should hear a crisp **C4 – E4 – G4** test arpeggio on your synth!
   - If using the optional `P1` LED, it will blink 6 times (3 Note Ons + 3 Note Offs).
   - **No sound?** Double-check DIN Pin 4 vs Pin 5 (remember the rear solder side is mirrored!).

### Path 2: Computer / DAW via USB (Zero Soldering!)
1. In [`dist/receiver_standalone.py`](../dist/receiver_standalone.py), change:
   ```python
   OUTPUT_MODE = "usb"
   ```
   and re-flash Receiver micro:bit #2.
2. Install the lightweight bridge dependencies on your computer:
   ```bash
   pip install pyserial mido python-rtmidi
   ```
3. *(Windows only)* Install free **[loopMIDI](https://www.tobias-erichsen.de/software/loopmidi.html)** and create a virtual port named `Beard Organ`. *(macOS & Linux create virtual ports automatically with `--virtual`!)*
4. Discover your serial port and start the bridge:
   ```bash
   python tools/usb_midi_bridge.py --list
   # Windows (with loopMIDI):
   python tools/usb_midi_bridge.py --serial COM5 --midi "Beard Organ" -v
   # macOS / Linux:
   python tools/usb_midi_bridge.py --serial /dev/tty.usbmodem14202 --midi "Beard Organ" --virtual -v
   ```
5. Open your DAW or software synth (Ableton, GarageBand, Logic, VCV Rack, FluidSynth), select **`Beard Organ`** as the MIDI Input, and press **A + B** on the Receiver to hear the test arpeggio!

---

## Step 3: Verify Wireless Radio Link

1. Power **Hat micro:bit #1** with the 2×AAA battery pack (verify it shows the music note icon on boot).
2. Look at the **bottom row (Row 4)** of the **Receiver micro:bit #2** LED matrix:
   - Within 1 second you should see **1 to 5 orange/red LEDs** lit on the bottom row—that is your live **RSSI radio signal strength meter** confirming the 600 ms heartbeat is arriving!
3. Test triggering on the desk:
   - Short-press **Button A** on the Hat once to enter **`LEG` (Hands-Free Legato)** mode, or touch a jumper wire between **`P0`** and **`GND`** in default **`GAT`** mode.
   - Tilt the Hat micro:bit left/right and up/down—you should hear notes across the scale and octaves immediately, and see the Receiver's top LEDs jump with every note!

---

## Step 4. Fit the bowler hat

![Side cutaway of the bowler with the battery at the back and the board facing forwards, plus front view and drum controls](diagrams/hat-ergonomics-axes.svg)

1. Mark the **front** of the sweatband with a small piece of tape. The bowler has a brim all the way round, so use this mark to align the electronics each time.
2. Fit a flat support inside the curved crown. Secure the board level on it with hook-and-loop strips. For the default `crown_up` setting, the LEDs face the top of the hat and the gold edge points towards your forehead.
3. Secure the two-AAA pack at the rear sweatband. Check that neither the board nor the battery presses on your head or shifts when you tilt.
4. For the chin switch or pressure pad, run the leads along the sweatband to the sensor. For hands-free legato, leave P0 disconnected and choose `LEG` with button A.
5. Put the bowler on before calibrating. If you remove the board, line it up with the front mark again before repeating calibration.

### Adapting the mount to other headwear

Choose `MOUNT_ORIENTATION` to match the board position. The preset named `hands_free_beanie` expects an upright board, unlike the standard bowler build.

| Hat style | Board position | `MOUNT_ORIENTATION` | Trigger options |
|---|---|---|---|
| **Baseball Cap** | Flat against inside top crown (`"crown_up"`) **OR** upright behind the front foam panel (`"front_vertical"`, LEDs facing forward). | `"crown_up"` or `"front_vertical"` | Great for **Brim Shadow (`OPT`)**, **Inertia (`NOD`)**, or **Piezo Temple Flex** tucked into the sweatband! |
| **Beanie / Knit Hat** | Sew a small felt pocket on the forehead band (`"front_vertical"`, LEDs outward—looks awesome glowing through loose knit!) and clip battery pack at the back rim. | `"front_vertical"` | Temple piezo or hands-free `LEG` / `NOD` / `MIC`. |
| **Helmet / Costume Hat** | Rigid foam recess at crown or forehead. | `"crown_up"` or `"front_vertical"` | Chin strap buckle switch (`SW`) or Velostat chin-cup pad (`FSR`). |

### Practical Mounting Tips
- **Strain Relief:** Loop the `P0` / `GND` trigger wires through a small stitch or zip-tie near the micro:bit so tugging the chin strap never pulls on the edge connector pads.
- **Keep Sweat Away:** Wrap the back of the micro:bit in a thin piece of craft foam or electrical tape so sweat/hair never bridges the gold pads or resets the board.
- **Weight Balance:** Placing the 2×AAA pack at the **back** of the sweatband offsets a heavier front brim and keeps the hat comfortable during vigorous headbanging!

---

## Step 5: Calibrate & Play!

1. Put the hat on and stand/sit in your natural, relaxed forward-looking posture.
2. Reach up and press **Buttons A + B together** on the Hat micro:bit (or power-cycle the hat while wearing it—it auto-calibrates 0.5 seconds after boot!).
3. The Hat captures your exact neutral pitch, neutral roll, and ambient light level, and sends a clean All-Notes-Off reset.
4. Now play:
   - **Crane neck up** → Octave goes UP (`C4 → C5 → C6`).
   - **Tuck chin down** → Octave goes DOWN (`C4 → C3 → C2`).
   - **Tilt ear left / right** → Walk down / up the current musical scale.
   - **Press chin switch / squeeze FSR / nod** → Fire expressive MIDI notes!

---

## Troubleshooting

| Symptom | Likely Cause | Fix |
|---|---|---|
| **Receiver `A+B` test chord makes no sound** | DIN Pin 4 & Pin 5 swapped, wrong MIDI channel, or V1 weak GPIO drive | Check front vs rear DIN-5 numbering; swap Pin 4 & Pin 5; set synth to Ch 1; on micro:bit V1 add the `74HC14` buffer (Circuit B). |
| **Receiver bottom RSSI row stays blank** | Hat battery dead/switched off, or mismatched `RADIO_GROUP` / `RADIO_CHANNEL` | Verify 2×AAA pack switch is ON (fresh batteries ≥2.6V) and both boards use `RADIO_GROUP = 202`, `RADIO_CHANNEL = 7`. |
| **Up/Down and Left/Right feel swapped or inverted** | Board mounted rotated 90° or upside down | Match `MOUNT_ORIENTATION` (`"crown_up"`, `"crown_down"`, `"front_vertical"`) or toggle `INVERT_PITCH` / `INVERT_ROLL` in `firmware/hat/main.py`. |
| **Notes jitter between two adjacent pitches** | Head posture hovering right on a boundary | Increase `hyst_ratio` slightly in `HysteresisQuantizer` (e.g., `0.28`) or widen `ROLL_MIN_DEG`/`ROLL_MAX_DEG`. |
| **Chin switch stays stuck ON or never fires** | Wiring open/short, or wrong Trigger Mode active | Hold **Button A** until HUD shows `SW`; check `P0` to `GND` continuity with a multimeter. |
| **FSR pad triggers even when untouched** | `FSR_ON_THRESH` too low for your pad's resting resistance | Raise `FSR_ON_THRESH` (e.g., `200`) and `FSR_OFF_THRESH` (`140`), or confirm `FSR_ACTIVE_LOW` matches your divider wiring. |
| **Synth note gets stuck after walking away** | Shouldn't happen—Watchdog clears after 2.5s! | Press **Button A** (or `P2` footswitch) on Receiver for instant global Panic across all 16 channels. |
| **Can't access USB Python REPL on Receiver** | `OUTPUT_MODE = "din"` redirects UART to `Pin 0` | Normal! Re-flashing over USB always works; switch `OUTPUT_MODE = "usb"` when debugging over serial. |
