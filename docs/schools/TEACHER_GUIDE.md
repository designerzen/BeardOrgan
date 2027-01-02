# <img src="../../web/hat.svg" width="42" height="42" alt="" /> Teacher & Educator Guide — Beard Organ in the Classroom

Start with the [bowler demo](https://designerzen.github.io/BeardOrgan/). Ask students to drag the bowler sideways, then upwards. Which movement changes the octave?

**Target Ages:** 9–18 (UK KS2–KS4 / US Grades 4–12 / After-School Maker & Music Tech Clubs)
**Subjects:** Computing, Music Technology, Physics (Gravity & Inertia), Design & Technology / Electronics
**Hardware Needed:** BBC micro:bit V1 or V2 (2 per station, or 1 shared Receiver + up to 4 student Hats!)
**Zero-Solder Classroom Option:** Works out of the box on school Chromebooks, Windows, or macOS using **HarmonEasy** or Chrome **WebSerial**—no soldering iron required!

---

## 1. Cross-Curricular Learning Objectives

| Subject | What Students Learn & Build |
|---|---|
| **Computing** | Wireless radio protocols (groups, channels, packet checksums), event loops, hysteresis filtering, binary/hex encoding in MIDI |
| **Music & Music Tech** | Musical scales (Major, Minor, Pentatonic, Blues, Dorian), octaves (+12 semitones), harmony/chords, MIDI channels & CC expression, ensemble timing |
| **Physics** | 3-axis acceleration (`1g = 9.8 m/s²`), separating static gravity (tilt angle) from dynamic inertia (nods/jerks), voltage dividers & variable resistance |
| **Design & Engineering** | Ergonomic wearable design, counterweight balance, strain relief, building custom switches & piezoresistive sensors from everyday materials |

---

## 2. Preventing Wireless Chaos: Classroom Radio Allocation

**CRITICAL CLASSROOM RULE:** By default, Beard Organ uses `RADIO_GROUP = 202`. If 15 pairs of students all leave `RADIO_GROUP = 202`, every hat in the room will trigger every computer!

Choose one of two classroom topologies:

### Topology A — Small-Group Band Pods (Recommended! Saves micro:bits!)
Put **3–4 students** at each computer running **HarmonEasy** (or the Beard Organ Web App via WebSerial):
- **1 Receiver micro:bit** plugged into the pod computer (`MAP_HAT_ID_TO_CHANNEL = True`)
- **Up to 4 Student Hats** on the SAME `RADIO_GROUP`, with unique `HAT_ID` (`0`, `1`, `2`, `3`):
  - Hat 0 → Ch 1 Lead • Hat 1 → Ch 2 Bass/Drone • Hat 2 → Ch 3 Chords • Hat 3 → Ch 10 Drums!

| Classroom Pod | `RADIO_GROUP` | `RADIO_CHANNEL` | Receiver Preset |
|---|---:|---:|---|
| **Pod A** | `101` | `7` | `receiver-harmoneasy-usb` |
| **Pod B** | `102` | `17` | `receiver-harmoneasy-usb` |
| **Pod C** | `103` | `27` | `receiver-harmoneasy-usb` |
| **Pod D** | `104` | `37` | `receiver-harmoneasy-usb` |
| **Pod E** | `105` | `47` | `receiver-harmoneasy-usb` |
| **Pod F** | `106` | `57` | `receiver-harmoneasy-usb` |

### Topology B — Paired Stations (1 Hat → 1 Receiver per Pair)
Assign each student pair their desk number as `RADIO_GROUP` (`101` through `115`). Students can customize `RADIO_GROUP` right inside the **Beard Organ Web Configurator** in 10 seconds before flashing!

---

## 3. Three Ready-to-Teach Lesson Plans

### Lesson 1: Flash, Tilt & Jam! (45–60 min • Zero Soldering)
**Goal:** Students understand accelerometers, wireless radio, and MIDI—and play a real musical scale with a hat within 15 minutes.

1. **Hook & Demo (5 min):** Put on a pre-built Beard Organ hat connected to the classroom speakers via **HarmonEasy** (or the Beard Organ Web App). Play a melody in `PMA` (Major Pentatonic—no wrong notes!) and then switch to `DRM` (Headbang Drumkit) to get instant laughter and curiosity.
2. **Mini-Lesson: MIDI = Sheet Music, Not Audio (10 min):** Display [`docs/diagrams/midi-explained.svg`](../diagrams/midi-explained.svg) on the projector. Explain the 3 bytes of Note On (`0x90`, `60`, `110`) and why adding `+12` jumps one octave.
3. **Hands-On Build & Flash (15 min):**
   - Show the [bowler cutaway](../diagrams/hat-ergonomics-axes.svg). For the classroom headband version, mount the micro:bit upright at the forehead with LEDs facing out. Secure the battery at the back.
   - Flash `beard-organ-hands-free-beanie-universal.hex` (hands-free `LEG` mode—no wires needed!) onto micro:bit #1, and `beard-organ-receiver-harmoneasy-usb-universal.hex` (or `receiver-usb-bridge`) onto micro:bit #2.
   - Plug Receiver micro:bit #2 into the computer USB port and connect to **HarmonEasy** (see [`docs/INTEGRATIONS.md`](../INTEGRATIONS.md)) or click **Connect device → Connect USB micro:bit** in the Beard Organ web app.
4. **Calibrate & Explore (15 min):**
   - Students press **A + B** while looking straight ahead to calibrate `(0°, 0°)`.
   - Challenge 1: Play a slow 5-note melody in Pentatonic (`PMA`) by tilting left/right.
   - Challenge 2: Jump up an octave by craning neck up, then back down.
   - Challenge 3: Press **Button A** to switch to `NOD` (Inertia Strike) and `DRM` (Drumkit).
5. **Wrap-Up & Showcase (10 min):** Each group demos a 10-second riff and explains which sensor axis changed octave vs note.

---

### Lesson 2: Engineer Your Own Trigger Switch! (60 min • Maker Electronics)
**Goal:** Students learn pull-up resistors, digital vs analog inputs, and build custom switches/pressure sensors without soldering.

1. **Explain Digital vs Analog on `Pin 0` (10 min):** Show [`docs/diagrams/chin-mechanisms.svg`](../diagrams/chin-mechanisms.svg).
   - **Digital (`SW`):** Either `0` (touching `GND`) or `1` (pulled up to `3V`). Like a light switch!
   - **Analog (`FSR`):** Reads `0–1023` depending on squeeze force. Like a dimmer knob!
2. **Maker Challenge (30 min):** Give each team alligator clips (`P0`, `GND`, `3V`), cardboard, aluminium foil / copper tape, foam spacers, and (optionally) a `3 × 3 cm` square of **Velostat** + `10 kΩ` resistor:
   - **Track A (Beginner — Digital Foil Switch):** Build a springy cardboard-and-foil chin-strap button or cheek-tap paddle clipped to `P0` and `GND`. Hold **Button A** on the Hat until HUD shows `SW`.
   - **Track B (Intermediate — Velostat Pressure Pad):** Sandwich Velostat between two copper-tape strips wired with a `10 kΩ` pull-up from `3V` to `P0`. Hold **Button A** until HUD shows `FSR`. Watch velocity & aftertouch change smoothly as you squeeze!
   - **Track C (Creative Stretch):** Try **Optical Brim Shadow (`OPT`)** or **V2 Breath Mic (`MIC`)** and compare responsiveness vs physical switches!
3. **Test & Compare (15 min):** Students record pros/cons of their trigger on [`STUDENT_WORKSHEET.md`](STUDENT_WORKSHEET.md) (latency, comfort, false triggers, expressiveness).
4. **Debrief (5 min):** Discuss why real instruments use hysteresis and debouncing.

---

### Lesson 3: The Classroom Hat Orchestra (60 min • Composition & Integration)
**Goal:** Small bands of 3–4 students combine multiple hats on different MIDI channels inside **HarmonEasy** (or GarageBand / BandLab / Sonic Pi) to compose and perform a 30-second song.

1. **Assign Roles per Pod (10 min):**
   - Player 1 (`HAT_ID = 0`, Ch 1): Melody (`GAT` or `LEG`, Minor Pentatonic `PMI`)
   - Player 2 (`HAT_ID = 1`, Ch 2): Bass Pedal (`DRN` Drone mode)
   - Player 3 (`HAT_ID = 2`, Ch 3): Harmony (`CHD` Chords or `ARP` Arpeggiator)
   - Player 4 (`HAT_ID = 3`, Ch 10): Beat (`DRM` Headbang Drumkit)
2. **Configure HarmonEasy / DAW (10 min):** Load [`integrations/harmoneasy/beard-organ-harmoneasy.json`](../../integrations/harmoneasy/beard-organ-harmoneasy.json) in **HarmonEasy** so all 4 hats lock into the same key and groove automatically, optionally forwarding MIDI into GarageBand / Ableton / BandLab to record!
3. **Rehearse (25 min):** Bands design a 3-part structure (Intro: Drone + Arp → Verse: Beat + Melody → Finale: Chords + Crash Cymbal!).
4. **Live Concert & Reflection (15 min):** Perform live! Use the Receiver **Panic Button (`A`)** to demonstrate clean cutoffs between bands.

---

## 4. Safety, Hygiene & Inclusive Accessibility

- **Shared Hats Hygiene:** Instead of passing tight chin straps between students, use **disposable paper crowns**, **clip-on forehead headbands** (`MOUNT_ORIENTATION = "front_vertical"`), or **hands-free modes (`LEG`, `NOD`, `OPT`, `MIC`)** so nothing touches faces/chins!
- **Battery Safety:** Use **2×AAA alkaline or NiMH** packs only (`3.0V max`). Never connect 9V batteries or unprotected LiPo cells to a micro:bit JST connector. Always tape over exposed alligator-clip metal near hair/skin.
- **Inclusive & Accessible Music Education:** Beard Organ is naturally an **assistive/adaptive musical instrument**. Students with limited hand/finger dexterity can play full multi-octave melodies, chords, and drums using gentle head tilts, breath (`MIC`), or eye/hand shadow (`OPT`)—adjust `ROLL_MIN_DEG`/`ROLL_MAX_DEG` (e.g., `-20` to `+20`) and `PITCH_MIN_DEG`/`PITCH_MAX_DEG` (`-15` to `+15`) for smaller comfortable ranges of motion!

---

## 5. Assessment Rubric

| Level | Criteria |
|---|---|
| **Developing** | Flashes both micro:bits, verifies RSSI radio link on Receiver Row 4, calibrates posture (`A+B`), and plays deliberate notes across octaves. |
| **Proficient** | Explains MIDI Status/Note/Velocity bytes, builds and tests a working trigger mechanism (`SW`, `FSR`, or hands-free), and performs a structured musical phrase in a chosen scale. |
| **Mastery** | Configures multi-hat `HAT_ID` + MIDI channels into HarmonEasy/DAW/Sonic Pi, tunes firmware parameters (hysteresis, deadzone, custom scale/CC mapping), and evaluates ergonomic trade-offs. |
