# Electrical & Software Troubleshooting Guide — Beard Organ

Use this systematic checklist and multimeter test-point table to isolate any issue in under 3 minutes.

---

## 1. Quick Fault Isolation Tree

```text
Start: No sound when tilting hat
  │
  ├─► Step 1: Press A + B on Receiver (C-E-G Test Chord)
  │     ├─► NO SOUND → Problem is between Receiver micro:bit and Synth/DAW (Go to §2)
  │     └─► SOUND OK → MIDI Output works! Go to Step 2.
  │
  ├─► Step 2: Check Receiver Bottom Row (Row 4 RSSI LEDs) while Hat is powered ON
  │     ├─► BLANK → Radio link not arriving (Go to §3)
  │     └─► LIT (1–5 LEDs) → Radio link is LIVE! Go to Step 3.
  │
  └─► Step 3: Check Hat 5×5 LED HUD while moving hat & activating trigger
        ├─► Dot stays dim (never brightens to 9) → Trigger not firing (Go to §4)
        └─► Dot brightens & moves, Receiver top LEDs light → Check Synth MIDI Channel (§5)
```

---

## 2. Receiver MIDI Output Diagnostics (Multimeter Test Points)

Measure with a digital multimeter (DC Volts, black probe on Receiver **`GND`**):

| Test Point | Expected Idle Voltage | What a Bad Reading Means |
|---|---|---|
| micro:bit `3V` pad | `3.1V – 3.3V` (USB) / `2.6V – 3.0V` (2×AAA) | Dead batteries or bad USB cable |
| DIN-5 **Pin 4** (unplugged) | `3.1V – 3.3V` | Open `33 Ω` resistor or wrong DIN pin |
| DIN-5 **Pin 5** (idle, no MIDI) | `3.1V – 3.3V` (UART idle HIGH) | Open `10 Ω` resistor, swapped pins, or `OUTPUT_MODE="usb"` still active! |
| DIN-5 **Pin 5** (during `A+B` chord) | Dips briefly to `~2.6V–3.0V` | If stuck flat at `0V`, `P0` is shorted to GND or `74HC14` only uses 1 inverter (inverted!) |
| DIN-5 **Pin 2** continuity to `GND` | `< 1 Ω` | Missing shield ground |

### Common Hardware MIDI Fixes
1. **Swap Pin 4 and Pin 5**: The #1 mistake is wiring the rear solder side like the front mating view. Swapping Pin 4 and Pin 5 is electrically safe and fixes most silent builds immediately.
2. **micro:bit V1 Weak Current Drive**: If your Receiver is a **V1** and works on a modern USB-MIDI interface but fails on a vintage synth, add the **`74HC14` dual-inverter buffer** (Schematic 2, Circuit B).
3. **TRS Type-A vs Type-B**: Korg/Roland/Boss/Make Noise use **Type-A** (Tip = Pin 5, Ring = Pin 4). Arturia/Novation/1010music use **Type-B** (Tip = Pin 4, Ring = Pin 5).

---

## 3. Wireless Radio Link Diagnostics

- **Verify matching config** on BOTH Hat and Receiver:
  - `RADIO_CHANNEL = 7`
  - `RADIO_GROUP = 202`
  - `RADIO_ADDRESS = 0x75626974`
  - `data_rate = radio.RATE_2MBIT`
- **Check Hat Boot Icon**: When turned on, the Hat flashes a music note (`Image.MUSIC_QUAVER`) for 500 ms and then shows `CAL`. If the Hat LEDs never light, check the JST-PH polarity and battery switch!
- **Interference**: Move both boards away from Wi-Fi routers / USB 3.0 hubs, or change `RADIO_CHANNEL` to `0` or `80` on both boards.

---

## 4. Trigger & Motion Diagnostics

| Issue | Diagnostic Check & Fix |
|---|---|
| **Chin Switch (`SW`) won't fire** | Hold `A` on Hat until it shows `SW`. Touch `P0` directly to `GND` with a jumper wire—if that plays, check chin switch wire continuity. |
| **FSR Pad (`FSR`) stuck ON or insensitive** | Confirm divider wiring: `3V → 10 kΩ → P0 → FSR → GND` uses `FSR_ACTIVE_LOW = True`. Use the legacy `legacy/makecode/plot-analog-pin` sketch or tweak `FSR_ON_THRESH` (`140` default) and `FSR_OFF_THRESH` (`95` default). |
| **Pitch / Roll feels backwards or rotated** | Match `MOUNT_ORIENTATION` (`"crown_up"`, `"crown_down"`, `"front_vertical"`) to how the board sits in your hat, or set `INVERT_PITCH = True` / `INVERT_ROLL = True`. |
| **Octave jumps while standing normally** | Put on the hat comfortably and press **A + B** on the Hat to re-calibrate neutral `(0°, 0°)`. |
| **Mic (`MIC`) triggers constantly from room noise** | Increase `MIC_ON_THRESH` (e.g., `85`) and `MIC_OFF_THRESH` (`60`), or switch to `SW`/`INR` in loud venues. |
| **V1 `MemoryError` or Flash Full** | Re-bundle with `python tools/bundle.py --compact` or flash the CI-built `beard-organ-*-universal.hex` directly! |

---

## 5. USB-Serial Bridge Diagnostics (`OUTPUT_MODE = "usb"`)

- **No COM / `/dev/ttyACM0` port found**: Make sure you're using a **data-capable micro-USB cable** (many cheap power-bank cables omit D+/D− data lines!).
- **Port opens but `-v` prints nothing**: Verify you flashed `receiver_standalone.py` with `OUTPUT_MODE = "usb"` (or `beard-organ-receiver-usb-universal.hex`), and press `A + B` on the Receiver—you should immediately see 6 `note_on`/`note_off` lines printed!
- **Windows DAW doesn't see virtual MIDI port**: Windows has no built-in virtual MIDI driver; install free **loopMIDI**, create a port named `Beard Organ`, and pass `--midi "Beard Organ"` (without `--virtual`).
