# <img src="../../web/hat.svg" width="42" height="42" alt="" /> Beard Organ — Student Lab Worksheet

**Name:** _________________________ &nbsp;&nbsp; **Team / Pod:** _________ &nbsp;&nbsp; **Radio Group:** _______ &nbsp;&nbsp; **Hat ID:** _____

---

## Part 1: How Does Your Hat Know Which Way You Move?

Inside your BBC micro:bit is a tiny chip called an **accelerometer**. Even when you stand completely still, **Earth's gravity** pulls down on it (`1g ≈ 1024 milli-g`). When you tilt your head, gravity shifts across the **X**, **Y**, and **Z** axes!

Put on your calibrated bowler hat or classroom headband and fill in what happens to the **5×5 LED dot** and the **musical sound**:

| Head Movement | Which Axis? (Pitch / Roll / Inertia) | LED Dot Moves... | Musical Effect |
|---|---|---|---|
| Look UP toward the ceiling | | Up / Down / Left / Right | |
| Tuck chin DOWN toward chest | | Up / Down / Left / Right | |
| Tilt LEFT ear toward shoulder | | Up / Down / Left / Right | |
| Tilt RIGHT ear toward shoulder | | Up / Down / Left / Right | |
| Give a quick, crisp NOD! | | | |

**Quick Question:** Why do we press **Buttons A + B together** when we first put the hat on?
> ___________________________________________________________________________________

---

## Part 2: Crack the Secret MIDI Code!

Remember: **MIDI is NOT sound—it is tiny 3-byte musical instructions!**
- Byte 1 = **Command + Channel**: `0x90` = Note On Ch 1, `0x80` = Note Off Ch 1, `0x99` = Drum Hit (Ch 10!), `0xB0` = Control Knob (CC)
- Byte 2 = **Note Number** (`60` = Middle C `C4`, adding `+12` = 1 octave higher, `-12` = 1 octave lower!)
- Byte 3 = **Velocity** (`0` = silent, `64` = medium, `127` = maximum loud!)

### Decode these 4 real MIDI messages from your Receiver:
1. `[ 0x90, 60, 120 ]` → Command: _______________ &nbsp; Note: _______ &nbsp; Loud or soft? ___________
2. `[ 0x80, 60, 0 ]`   → What just happened to that note? _____________________________________
3. `[ 0x90, 72, 50 ]`  → Which octave C is note `72` (`60 + 12`)? _______ &nbsp; Loud or soft? ________
4. `[ 0x99, 38, 115 ]` → Hint: Channel 10 (`0x99`) is Drums, and `38` is Snare! What happened?
   ___________________________________________________________________________________

### Challenge Math!
If Middle C (`C4`) is MIDI note **60**, what MIDI note number is:
- **C5** (1 octave up): `60 + 12 = _____`
- **C3** (1 octave down): `60 - 12 = _____`
- **G4** (7 semitones above C4): `60 + 7 = _____`

---

## Part 3: Engineer Your Trigger Mechanism

Circle the trigger mechanism your team tested today:
> `SW` (Cardboard/Foil Switch) &nbsp;|&nbsp; `FSR` (Velostat Pressure Pad) &nbsp;|&nbsp; `INR` (Inertia Nod) &nbsp;|&nbsp; `AUT` (Tilt Deadzone) &nbsp;|&nbsp; `MIC` (V2 Breath) &nbsp;|&nbsp; `OPT` (Brim Shadow)

1. **Draw a quick sketch of how you mounted your micro:bit, battery pack, and trigger in your hat:**
   *(Use the back of this sheet or a notebook page—label `P0`, `GND`, and where the battery counterweight sits!)*
2. **Test & Rate Your Trigger (1 = tricky, 5 = awesome):**
   - Comfort: `1 2 3 4 5` &nbsp;•&nbsp; Timing Accuracy: `1 2 3 4 5` &nbsp;•&nbsp; Expressiveness: `1 2 3 4 5`
3. **One improvement I would make for Version 2:**
   > ___________________________________________________________________________________

---

## Part 4: Hat Band Performance Plan (30-Second Song)

| Band Member | Hat ID | MIDI Channel | Mode (`GAT`/`LEG`/`NOD`/`CHD`/`ARP`/`DRM`/`DRN`) | Scale | Role in Song |
|---|---:|---:|---|---|---|
| 1. | 0 | Ch 1 | | | |
| 2. | 1 | Ch 2 | | | |
| 3. | 2 | Ch 3 | | | |
| 4. | 3 | Ch 10 | `DRM` | — | Beat / Drums |

---

> **Teacher Answer Key (Part 2):**
> 1. Note On Ch 1, Middle C (`C4`), Loud (`120`).
> 2. Middle C was released (Note Off).
> 3. `C5` (one octave above Middle C), Soft/Medium-soft (`50`).
> 4. Loud Acoustic Snare hit on Drum Channel 10!
> Math: `C5 = 72`, `C3 = 48`, `G4 = 67`.
