# Trigger Mechanisms & Control Modes — Beard Organ

The original Beard Organ used a **chin-controlled resistive switch ("chinterface")** to gate notes while head motion selected pitch and octave. This version preserves and refines that classic mechanism while adding **5 alternate trigger mechanisms** and **7 musical control modes** so you can play with any hat style—chin strap or completely hands-free!

![Hat Ergonomics and Motion Axes](diagrams/hat-ergonomics-axes.svg)

---

## 1. Trigger Mechanisms (How Notes Are Fired)

Hold **Button A (~1.2 seconds)** on the hat micro:bit to cycle through all trigger mechanisms (`SW → FSR → INR → AUT → MIC → OPT`), or change `DEFAULT_TRIGGER` in `firmware/hat/main.py`.

| ID | HUD Code | Mechanism | Hardware Needed | Best For | Pros / Cons |
|---|---|---|---|---|---|
| `TRIG_SWITCH` | `SW` | **Classic Chin / Beard Switch** | Momentary switch, conductive fabric snap, or magnetic reed switch between `P0` & `GND` | Tight organ phrasing, staccato riffs, traditional Beard Organ feel | **+** Rock-solid crisp timing, zero false triggers.<br>**−** Needs chin strap or beard clip. |
| `TRIG_FSR` | `FSR` | **Velostat / FSR Pressure Pad** | `10 kΩ` pull-up + Velostat/FSR pad between `P0` & `GND` (or protected Piezo disc) | Expressive synth leads, brass/string swells, jaw-clench playing | **+** Sends live **Velocity**, **Channel Aftertouch**, and **CC#11 Expression**!<br>**−** Needs initial threshold tuning (`FSR_ON_THRESH`). |
| `TRIG_INERTIA` | `INR` | **Hands-Free Inertia / Nod Strike** | **None!** (Onboard accelerometer) | Plucks, pianos, marimbas, headbanging, any everyday hat | **+** Zero extra parts or wires.<br>**−** Notes sustain for a fixed decay (`NOD_HOLD_MS`) rather than arbitrary hold. |
| `TRIG_AUTO` | `AUT` | **Continuous Tilt Deadzone** | **None!** (Onboard accelerometer) | Theremin-style gliding melodies, ambient pads, hands-free jams | **+** Effortless; simply hold head centered upright to rest.<br>**−** Harder to repeat the exact same note twice without dipping back to center. |
| `TRIG_MIC` | `MIC` | **Breath / Hum / Tongue-Click** *(V2 Only)* | **None!** (micro:bit V2 onboard microphone) | Wind-controller style playing, puffing air toward the brim, rhythmic tongue clicks | **+** Completely hands-free with continuous breath volume (CC#11)!<br>**−** Sensitive to loud stage PA bleed (raise `MIC_ON_THRESH` on stage). |
| `TRIG_OPTICAL` | `OPT` | **Optical Brim Shadow / Hand Wave** | **None!** (Onboard 5×5 LED matrix light sensor) | Theatrical stage magic—wave a hand near the brim or tip hat down into shadow | **+** Zero wiring, visually dramatic.<br>**−** Requires consistent ambient stage/room lighting (re-calibrate with `A+B` if lights change). |

### Alternate Mechanical & Sensor Ideas (Plug Right Into `SW` or `FSR`!)
- **Contactless Magnetic Chin Strap (`SW`)**: Sew a tiny glass **reed switch** (or 3.3V Hall-effect sensor) into the hatband/strap and clip a tiny neodymium magnet to your collar or beard bead. Tucking or jutting your chin closes the circuit silently with zero mechanical wear!
- **DIY Velostat "Chinterface" Pad (`FSR`)**: Cut a `2 × 4 cm` strip of conductive **Velostat** (3M antistatic bag material) and sandwich it between two strips of copper foil tape soldered to silicone leads, wrapped in soft felt. Clenching your jaw against the chin strap gives silky analog pressure control!
- **Temple-Flex Jaw Clench Sensor (`FSR`, `FSR_ACTIVE_LOW = False`)**: Tape a 20 mm piezo disc (with the `1 MΩ` resistor + `3.3V` Zener clamp from Schematic 1) inside the hat sweatband right against your temple (`temporalis` muscle). Clenching your teeth flexes the temple slightly and triggers notes invisibly—no chin strap at all!
- **Bite Switch / Mouth Tube (`SW`)**: For bicycle-helmet or performance builds, a sealed silicone bite switch gives millisecond rhythmic precision.

![Trigger Mechanisms Mechanical Guide](diagrams/chin-mechanisms.svg)

---

## 2. The 8 Musical Control Modes

Short-press **Button A** on the hat micro:bit to cycle through modes:

### 1. `GAT` — Classic Beard Organ (`MODE_GATE`)
- **Pitch (Up/Down)** selects Octave (`C2`–`C6`).
- **Roll (Left/Right)** selects Note in the active scale.
- **Trigger** gates the note On/Off.
- When `GATE_ALLOW_SLIDE = True` (default), tilting left/right while holding the chin switch cleanly glides note-to-note (`Note On` new → `Note Off` old) for smooth legato synth lines.
- Set `GATE_ALLOW_SLIDE = False` for locked-pitch mode where tilting while holding bends pitch smoothly (`ENABLE_VIBRATO_BEND = True`)!
- With `FSR`, `MIC`, or `OPT` triggers, pressure/breath streams continuous **Channel Aftertouch** and **CC#11 Expression**.

### 2. `LEG` — Hands-Free Theremin Legato (`MODE_LEGATO`)
- Hold your head level inside the neutral deadzone (`±10°`) for silence.
- Tilt Left, Right, Up, or Down past the deadzone and notes play automatically and glide seamlessly across the scale.
- **Bonus with Chin Switch**: Pressing the chin switch in `LEG` mode acts as a **Freeze/Hold** pedal, turning head roll into **Mod Wheel (CC#1)** vibrato while the held note sustains!

### 3. `NOD` — Inertia Strike / Percussive (`MODE_NOD`)
- Tilt Left/Right and Up/Down to aim your note (watch the dim target dot on the 5×5 LED matrix!).
- Give a crisp **nod or head-snap** to strike the note! Strike hardness maps directly to **MIDI Velocity (`50–127`)**.
- **Bonus with Chin Switch**: Pressing the chin switch acts as a **Piano Sustain Pedal (CC#64)** so you can ring out arpeggiated nods!

### 4. `CHD` — Harmonic Chord Hat (`MODE_CHORD`)
- Roll selects the **diatonic scale degree** (`I, ii, iii, IV, V, vi, vii°`).
- Pitch selects the octave (`C2`–`C6`).
- Trigger fires a rich **3-note diatonic triad**.
- Give an energetic nod (`dyn ≥ 320 mg`) or squeeze firmly on the FSR pad (`pressure ≥ 96`) to bloom the chord into a **4-note 7th chord**!

### 5. `ARP` — Motion Arpeggiator (`MODE_ARP`)
- Hold trigger (or use `AUT` trigger) to pulse a musical up-down arpeggio (`Root → 3rd → 5th → Octave → 5th → 3rd`) built on the aimed scale degree.
- **Craning neck up** speeds up the arpeggio tempo (up to ~95 ms/step); **tucking chin down** slows it into a hypnotic groove (~280 ms/step)!

### 6. `DRM` — Headbang Drumkit (`MODE_DRUM`, MIDI Channel 10)
- Honors the original `drumkit.py` by turning your head into a 6-piece General MIDI drumkit:
  - **Nod Down / Center** (or Chin Switch press) → **Kick Drum** (`36`)
  - **Whip / Snap Left** (`roll ≤ -18°`) → **Acoustic Snare** (`38`)
  - **Whip / Snap Right** (`roll ≥ +18°`) → **Closed Hi-Hat** (`42`) *(hold Chin Switch for **Open Hi-Hat** `46`!)*
  - **Snap Up** (`pitch ≥ +16°`) → **Crash Cymbal** (`49`)
  - **Quick Lateral Shake** → **Low / Mid Toms** (`45` / `47`)

### 7. `CC` — Wireless 3D Expression Controller (`MODE_CC`)
- Sends no notes—turns the hat into a wireless studio/stage MIDI FX controller to pair alongside a keyboard, guitar, or drum machine:
  - **Roll (Left/Right)** → **CC#74 (Filter Cutoff)** `0–127`
  - **Pitch (Up/Down)** → **CC#1 (Modulation Wheel)** `0–127`
  - **Inertia / FSR / Breath** → **CC#11 (Expression)** `0–127`
  - **Chin Switch** → **CC#64 (Sustain Pedal)** `0 / 127`

### 8. `DRN` — Organ Pedal-Point Drone + Melody (`MODE_DRONE`)
- Triggering (`SW`, `FSR`, `INR`, `MIC`, `OPT`) **toggles** a sustained bass root drone one octave below your current octave—classic pipe-organ / bagpipe pedal point!
- While the drone is latched, tilting your head outside the neutral deadzone plays an expressive legato lead melody over the sustained bass drone. Trigger again to release the drone cleanly.

> **Optional Extras in `firmware/hat/main.py`:**
> - `ENABLE_NEOPIXEL = True`: Drives 1–3 WS2812B LEDs on `Pin 1` with live octave/note colors.
> - `ENABLE_LOCAL_AUDIO = True`: Plays live note previews through the **micro:bit V2 built-in speaker** so you can practice anywhere without a synth!
> - `MIDI_PROGRAM = 19`: Automatically sends a General MIDI Program Change (e.g. `19` = Church Organ) on boot.

---

## 3. Musical Scales (`Button B`)

Short-press **Button B** on the hat micro:bit to cycle scales:

| Code | Scale | Semitone Offsets | Musical Character |
|---|---|---|---|
| `MAJ` | Major (Ionian) | `0, 2, 4, 5, 7, 9, 11, 12` | Bright, organ/pop melodies |
| `MIN` | Natural Minor (Aeolian) | `0, 2, 3, 5, 7, 8, 10, 12` | Moody, cinematic |
| `PMA` | Major Pentatonic | `0, 2, 4, 7, 9, 12, 14, 16` | Impossible to play a wrong note! Great for demos |
| `PMI` | Minor Pentatonic | `0, 3, 5, 7, 10, 12, 15, 17` | Rock/funk/synth solos |
| `BLU` | Blues Scale | `0, 3, 5, 6, 7, 10, 12, 15` | Expressive blues & jazz licks |
| `DOR` | Dorian Mode | `0, 2, 3, 5, 7, 9, 10, 12` | Funky minor with bright 6th |
| `CHR` | Chromatic | `0..12` (all 13 semitones) | Full 12-tone access for skilled players |

---

## 4. On-Board Button Cheat Sheet

### Hat micro:bit #1
| Gesture | Action | LED Feedback |
|---|---|---|
| **Short press A** | Cycle Control Mode (`GAT`, `LEG`, `NOD`, `CHD`, `ARP`, `DRM`, `CC`, `DRN`) | 3-letter scroll |
| **Short press B** | Cycle Scale (`MAJ`, `MIN`, `PMA`, `PMI`, `BLU`, `DOR`, `CHR`) | 3-letter scroll |
| **Long hold A (1.2s)** | Cycle Trigger Mechanism (`SW`, `FSR`, `INR`, `AUT`, `MIC`, `OPT`) | 2–3 letter scroll |
| **Long hold B (1.2s)** | Cycle MIDI Channel (`Ch 1` → `Ch 2` → `Ch 3` → `Ch 4`) | `C1`..`C4` |
| **Press A + B** | **Calibrate neutral posture (0°, 0°)** + Ambient Light + All Notes Off | `CAL` |
| **Touch Logo (V2)** | Instant Mute / Unmute + Panic | `X` / `O` |

### Receiver micro:bit #2
| Gesture | Action | LED Feedback |
|---|---|---|
| **Press A** *(or Pin 2 Footswitch)* | **Global MIDI Panic** (Note Off + CC 123 + CC 120 on all 16 channels) | `!` |
| **Press B** | Cycle Global Octave Transpose (`0` → `+1` → `-1`) | `0`, `+`, `-` |
| **Press A + B** | Play **C4–E4–G4 Test Arpeggio** directly out MIDI port | `T` |

---

## 5. Multi-Hat Ensemble Setup

Want a whole **Hat Band** playing together into a single synth rack or DAW?
1. Keep all hats and the Receiver on the same `RADIO_GROUP = 202` and `RADIO_CHANNEL = 7`.
2. Give each hat a unique `HAT_ID` (`0`, `1`, `2`, ...) and desired `MIDI_CHANNEL` (e.g., Hat 0 = Ch 1 Lead, Hat 1 = Ch 2 Bass, Hat 2 = Ch 3 Chords, Hat 3 = Drumkit Ch 10).
3. Optionally set `MAP_HAT_ID_TO_CHANNEL = True` on the Receiver to enforce `Hat ID → MIDI Channel` automatically (Drum Channel 10 is always preserved).
4. Each hat gets its own independent sequence deduplicator and 2.5-second stuck-note watchdog on the Receiver!
