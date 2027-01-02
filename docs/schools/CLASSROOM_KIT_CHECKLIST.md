# <img src="../../web/hat.svg" width="42" height="42" alt="" /> Classroom Kit & Workshop Prep Checklist — Beard Organ

Practical purchasing, pre-flashing, and 30-second troubleshooting guide for teachers running a 10–30 student workshop.

---

## 1. Classroom Kit Sizing (Example: 24 Students in 6 Band Pods of 4)

Using **Band Pods** (4 student Hats sharing 1 Receiver micro:bit plugged into 1 pod computer running **HarmonEasy** or Chrome WebSerial) cuts hardware cost almost in half!

### Option A: Zero-Solder School Kit (24 Students / 6 Pods)
| Qty | Item | Notes |
|---:|---|---|
| 30 | BBC micro:bit **V2** (24 Hats + 6 Receivers) | V2 adds built-in Mic (`MIC`) + speaker preview + Touch Logo mute! |
| 24 | 2×AAA Battery Holders with JST-PH plug & switch | Label each pack with matching Hat ID (`A0`..`F3`) |
| 60 | AAA Rechargeable NiMH Batteries + multi-bay charger | 48 in use + 12 charged spares |
| 6 | Micro-USB **Data** Cables (verify they transfer data, not charge-only!) | Plugs the 6 Receivers into 6 pod laptops/Chromebooks |
| 24 | Bowler hats or classroom substitutes such as paper crowns and headbands | Easy to sanitize / take home |
| 2 rolls | Adhesive Velcro dots + masking tape + 2mm EVA craft foam | Fast, damage-free mounting inside hats |
| 6 | Pair of desktop speakers or headphone splitter + 4 headphones per pod | Headphone splitters keep a 24-student classroom calm! |

### Option B: Add Lesson 2 DIY Electronics Pack (Optional, ~$35 for Whole Class)
| Qty | Item | Purpose |
|---:|---|---|
| 48 | Alligator-clip test leads (red/black/blue) | Solderless connection to `P0`, `3V`, `GND` |
| 1 roll | Conductive Copper Foil Tape (6 mm) + Cardboard scraps | DIY foil chin/cheek switches |
| 2 sheets | 3M Velostat Piezoresistive Sheet (11"×11", cut into 3×3 cm squares) | DIY pressure-sensitive chin pads (`FSR`) |
| 30 | `10 kΩ` 1/4W resistors | Pull-up divider for Velostat pads |

---

## 2. 15-Minute Pre-Class Setup Workflow

1. **Download Pre-Built Universal `.hex` Files** from the repository's **GitHub Releases** (or GitHub Pages Download Hub):
   - Receivers: `beard-organ-receiver-harmoneasy-usb-universal.hex` (for HarmonEasy / Hairless) or `beard-organ-receiver-usb-bridge-universal.hex` (for Chrome WebSerial / `usb_midi_bridge.py`).
   - Hats: `beard-organ-hands-free-beanie-universal.hex` (Lesson 1, upright headband) or `beard-organ-hat-universal.hex` (Lesson 2).
2. **Assign Unique Radio Groups per Pod (`101`–`106`)**: Use the **Beard Organ Web Configurator** (`web/index.html`) to generate one Receiver `.py` and 4 Hat `.py` files per pod (`HAT_ID = 0, 1, 2, 3`), or have students set them in Lesson 3.
3. **Test One Station Before Students Arrive**:
   - Plug Receiver into USB → open **HarmonEasy** (or Beard Organ Web App → **Connect device → Connect USB micro:bit**) → press **A + B** on the Receiver → confirm you hear the `C-E-G` test chord through the pod speakers/headphones!

---

## 3. 30-Second Classroom Troubleshooting

| Problem in Class | Instant Fix |
|---|---|
| *"My hat is playing the table next to me!"* | Both tables share `RADIO_GROUP = 202`. Give each pod its own `RADIO_GROUP` (`101`, `102`, ...). |
| *"Computer doesn't see the Receiver micro:bit!"* | Swap the micro-USB cable—many cheap cables are power-only with no data wires. |
| *"A note won't stop playing!"* | Tap **Button A** on the Receiver (`!` Panic), or turn the Hat off for 2.5 seconds (Watchdog clears it automatically!). |
| *"My student's head tilt feels backwards!"* | Check that the micro:bit gold edge pins point toward the **front brim** (or switch `MOUNT_ORIENTATION` to `"front_vertical"` for headbands/beanies). |
| *"No sound in Chrome on Chromebook!"* | Drag the bowler and check the speaker button and volume slider. |
