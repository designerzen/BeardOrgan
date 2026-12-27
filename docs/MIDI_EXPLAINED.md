# MIDI Explained From Scratch — A Visual Guide for Makers & Schools

If you have never worked with **MIDI** before, this guide explains everything you need to understand how a tiny BBC micro:bit inside a hat can play a grand piano, a roaring church organ, a drum machine, or control stage lights—without ever sending a single sound wave over the wire!

![MIDI Explained Visual Poster](diagrams/midi-explained.svg)

---

## 1. The Big Secret: MIDI Is Sheet Music, NOT Audio!

The #1 thing to know about MIDI (**Musical Instrument Digital Interface**, invented in 1983 and still used by almost every synth, keyboard, and DAW on Earth):

- **Audio** (like a headphone cable or MP3 file) carries **actual sound vibrations**.
- **MIDI** carries **tiny performance instructions**—like digital sheet music sent in real time:
  - *"Hey Synthesizer on Channel 1: start playing Middle C right now, fairly loudly!"*
  - *"Now turn the brightness knob up to 80%!"*
  - *"Okay, let go of Middle C now!"*

Because MIDI only sends instructions (usually **2 or 3 bytes per event**!), a tiny low-power microcontroller like the BBC micro:bit can drive a $5,000 studio synthesizer, a symphony orchestra plugin in **HarmonEasy** or **GarageBand**, or a 16-piece virtual band with **less than 2 milliseconds of delay**.

---

## 2. Anatomy of a MIDI Message (Bytes, Bits & Hex)

Every standard MIDI note message is just **3 numbers (bytes)** sent one after another:

```text
Byte 1: STATUS BYTE        Byte 2: DATA BYTE 1        Byte 3: DATA BYTE 2
[ 1 c c c | n n n n ]      [ 0 d d d d d d d ]        [ 0 d d d d d d d ]
  │  └─cmd   └─channel       └─always 0 (0..127)        └─always 0 (0..127)
  └─always 1 (128..255)
```

- **Rule of the Top Bit (MSB):**
  - If the first bit is **`1`** (values `128–255`, hex `0x80–0xFF`), it is a **Status Byte** (it starts a new command).
  - If the first bit is **`0`** (values `0–127`, hex `0x00–0x7F`), it is a **Data Byte** (note number, loudness, knob position).
  - *This is why almost every number in MIDI runs from **0 to 127**!*

### Example: Playing Middle C (`C4`) Loudly on Channel 1

| Byte | Hex | Decimal | Binary | Meaning |
|---|---|---|---|---|
| **1. Status** | `0x90` | `144` | `1001 0000` | `1001` (`0x90`) = **Note On**, `0000` (`0`) = **Channel 1** |
| **2. Note** | `0x3C` | `60` | `0011 1100` | **MIDI Note 60** = Middle C (`C4`, 261.6 Hz) |
| **3. Velocity** | `0x6E` | `110` | `0110 1110` | **Loudness / Strike Speed** = `110` out of `127` (loud!) |

And when you lift your chin off the switch, the Hat sends **Note Off**:
- `0x80` (`Note Off`, Ch 1), `0x3C` (`60` = Middle C), `0x00` (release velocity `0`).

> **Why did our code clamp every data value to `0..127`?** If a bug ever accidentally sent `128` (`0x80`) as a note or velocity, the receiving synth would think a brand-new Status command started and scramble the music! Clamping guarantees clean MIDI 100% of the time.

---

## 3. MIDI Note Numbers & Octaves (How Head Tilt Becomes Pitch)

In MIDI, every semitone (every white and black key on a piano) is numbered sequentially from **0 (`C-1`)** to **127 (`G9`)**. Moving up **1 octave** always adds **`+12`**!

| Octave | C | D | E | F | G | A | B | Beard Organ Neck Pitch |
|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **Octave 2** | **36** | 38 | 40 | 41 | 43 | 45 | 47 | Chin tucked all the way down (`-32°`) |
| **Octave 3** | **48** | 50 | 52 | 53 | 55 | 57 | 59 | Looking slightly down (`-16°`) |
| **Octave 4** | **60** *(Middle C)* | 62 | 64 | 65 | 67 | **69** *(440 Hz)* | 71 | **Neutral head posture (`0°`)** |
| **Octave 5** | **72** | 74 | 76 | 77 | 79 | 81 | 83 | Looking slightly up (`+16°`) |
| **Octave 6** | **84** | 86 | 88 | 89 | 91 | 93 | 95 | Neck craned up (`+32°`) |

Look at `scale_note()` in [`firmware/shared/midi_proto.py`](../firmware/shared/midi_proto.py):
```python
midi_note = (octave + 1) * 12 + root_offset + semitone
```
- Neutral posture (`octave = 4`, C Major step `0` → `semitone = 0`): `(4 + 1) * 12 + 0 = 60` (`C4`)!
- Tilt right 2 steps in C Major (`semitone = 4`): `60 + 4 = 64` (`E4`)!
- Crane neck up 1 octave (`octave = 5`): `(5 + 1) * 12 + 4 = 76` (`E5`)!

---

## 4. Channels (1–16) & The Magic of Channel 10 (Drums)

A single MIDI cable (or USB link) carries **16 independent channels** simultaneously—think of them like 16 players in an orchestra reading from the same conductor:

- Humans count channels **1 to 16**; computers store them zero-indexed as **`0` to `15`** in the bottom 4 bits of the Status byte:
  - `0x90` = Note On, **Channel 1** (Lead Hat)
  - `0x91` = Note On, **Channel 2** (Bass/Drone Hat)
  - `0x92` = Note On, **Channel 3** (Chord Pad Hat)
  - `0x99` = Note On, **Channel 10** (**General MIDI Drums!**)
- **Channel 10 (`0x99`) is special:** Under the General MIDI standard, every note number on Channel 10 triggers a different percussion instrument instead of a musical pitch (`36` = Kick Drum, `38` = Snare, `42` = Closed Hi-Hat, `46` = Open Hi-Hat, `49` = Crash Cymbal). That is how Beard Organ's `DRM` (Headbang Drumkit) mode works on almost every synth, DAW, and **HarmonEasy** automatically!

---

## 5. Every MIDI Message Type Used by Beard Organ

| Message | Status Hex | Length | Bytes | How Beard Organ Uses It |
|---|---|---|---|---|
| **Note Off** | `0x8n` | 3 bytes | `[0x8n, note, 0]` | Released when chin switch lifts, head returns to neutral, or nod decay finishes (sent 2× over radio for safety!) |
| **Note On** | `0x9n` | 3 bytes | `[0x9n, note, vel]` | Starts a note with velocity from inertia or FSR pressure |
| **Control Change (CC)** | `0xBn` | 3 bytes | `[0xBn, cc#, val]` | Turns virtual knobs! See table below |
| **Program Change** | `0xCn` | 2 bytes | `[0xCn, patch]` | Switches instrument sound (e.g., `19` = Church Organ, `81` = Saw Lead) |
| **Channel Aftertouch** | `0xDn` | 2 bytes | `[0xDn, press]` | Continuous squeeze pressure from Velostat/FSR chin pad or V2 breath mic while holding a note |
| **Pitch Bend** | `0xEn` | 3 bytes | `[0xEn, lsb, msb]` | Smooth 14-bit (`0–16383`, center `8192`) vibrato/pitch wobble in locked-note `GAT` mode |

### Key Control Change (CC#) Numbers Used by Beard Organ

| CC # | Standard Name | Beard Organ Control | Musical Effect |
|---:|---|---|---|
| **CC 1** | Modulation Wheel | Pitch in `CC` mode; Roll while holding switch in `LEG` mode | Vibrato / shimmer / reverb depth |
| **CC 11** | Expression | Velostat FSR squeeze, V2 Mic breath, or Inertia | Dynamic swell like an organ volume pedal |
| **CC 64** | Sustain Pedal | Chin switch in `NOD` and `CC` modes (`0` = up, `127` = down) | Rings out struck notes like a piano pedal |
| **CC 74** | Brightness / Filter Cutoff | Roll Left–Right in `CC` mode | Opens/closes synthesizer low-pass filter ("wah" sweep!) |
| **CC 120** | All Sound Off | Receiver Panic Button A / Pin 2 Footswitch | Instantly silences even long reverb/release tails |
| **CC 123** | All Notes Off | Hat `A+B` Calibrate, Receiver Panic, or 2.5s Watchdog | Emergency un-stick for all held notes |

---

## 6. How MIDI Travels Physically: DIN-5 vs TRS vs USB-Serial (micro:bit)

### A. Classic 5-Pin DIN & 3.5mm TRS-A (Hardware Synths)
- Runs over an asynchronous serial UART at **31,250 bits per second** (`8-N-1`: 8 data bits, no parity, 1 stop bit).
- Uses a **5 mA optical current loop** (an optocoupler LED inside the synth's MIDI IN isolates grounds so two mains-powered instruments never create electrical hum!).
- On 3.3V boards like the BBC micro:bit, the official **CA-033** update uses **`33 Ω`** (+3.3V → Pin 4) and **`10 Ω`** (TX `Pin 0` → Pin 5).

### B. USB-MIDI vs micro:bit USB-Serial (Why HarmonEasy / Bridge Is Needed!)
Here is a detail that trips up almost every micro:bit beginner:
- Most commercial MIDI keyboards appear to your computer as a **USB-MIDI Class Device** automatically.
- The BBC micro:bit's USB interface chip only exposes **USB Mass Storage** (the `MICROBIT` drive for dragging `.hex` files) and **USB CDC Serial** (a COM / `/dev/ttyACM` port)—**NOT** native USB-MIDI!
- **The Clean Solution:** The Beard Organ Receiver sends standard MIDI bytes over its USB Serial port at **115,200 baud** (`OUTPUT_MODE = "usb"` or `"usb_raw"`). Software on the computer—such as a **configured HarmonEasy** setup, our lightweight `tools/usb_midi_bridge.py`, **Hairless MIDI↔Serial**, or **WebSerial right inside Chrome/Chromebook**—reads those bytes with <2 ms latency and plays sound directly OR forwards them into any DAW as a real MIDI port!

---

## 7. Why "Stuck Notes" Happen in MIDI (and How Beard Organ Fixes Them)

Because MIDI sends **Note On** and **Note Off** as two separate events, if a wireless packet carrying **Note Off** ever gets lost—or if a student turns off their hat battery while holding a note—the synthesizer has no idea the player stopped and will drone that note forever!

Beard Organ uses **three layers of protection**:
1. **Redundant Note Off (`2×`):** Every Note Off is sent twice over radio (2 ms apart) with the same sequence number; the Receiver drops the duplicate if both arrive.
2. **Active Note Watchdog (`2.5 s`):** The Hat sends a tiny heartbeat every `600 ms`. If the Hat disappears for 2.5 seconds, the Receiver looks up every held note in `active_notes[hat_id]` and sends `Note Off` + `CC#123` automatically.
3. **Hardware Panic (`Button A` / `Pin 2`):** One tap silences all 16 MIDI channels instantly.
