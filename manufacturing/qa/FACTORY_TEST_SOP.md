# End-of-Line (EoL) Factory Quality Control & Test SOP

**Document ID:** `BO-QA-SOP-001 Rev A`
**Applies To:** `beard-organ-hat-carrier` (`BO-PCB-HAT`), `beard-organ-receiver-midi` (`BO-PCB-RX`), and Final Kitted Units.

---

## 1. Incoming PCBA Inspection (AOI + Visual Gate)

Reject or rework any board failing the following checks before assembly:
1. **Board Dimensions & Finish:** No burrs on `Edge.Cuts`; all 5 micro:bit `4.0 mm` ring pads clean, bright ENIG/HASL with zero solder mask encroachment.
2. **Polarity Critical Parts:**
   - **Hat Carrier (`BO-PCB-HAT`):** `D1` (`BZT52C3V3`) cathode bar oriented toward `P0` (NOT `GND`); `Q1` (`AO3401A`) SOT-23 seated squarely; `J1/J2/J3` JST-PH key notches facing board perimeter.
   - **Receiver MIDI (`BO-PCB-RX`):** `U1` (`74HC14D`) Pin-1 dot aligned; `U2` (`6N138S`) Pin-1 dot aligned; `D1` (`1N4148WS`) cathode toward Pin 4; `LED1` (Green) & `LED2` (Blue) cathode markings toward `GND`.
3. **Power-Rail Short Check (Unpowered Multimeter Continuity):**
   - Resistance between `3V` and `GND` MUST be **`> 10 kΩ`** on both boards before inserting a micro:bit or applying power!

---

## 2. Firmware Pre-Flashing Station

1. Connect a golden USB programming jig to the BBC micro:bit V2 units:
   - **Hat Unit micro:bit #1:** Copy `beard-organ-hat-universal.hex` (from latest GitHub Release `beard-organ-firmware-hex`) onto the `MICROBIT` drive; verify music-note boot icon (`♪`) appears.
   - **Receiver Unit micro:bit #2:** Copy `beard-organ-receiver-universal.hex` (or `beard-organ-receiver-usb-bridge-universal.hex` for School/HarmonEasy SKU) onto `MICROBIT`; verify target boot icon appears.
2. Bolt each micro:bit onto its carrier PCB using 5× M3 screws + nylon washers through the 5 gold ring holes (`P0, P1, P2, 3V, GND`); torque gently to **`0.25 N·m`** (hand-tight—never over-torque FR-4!).

---

## 3. Automated Functional QC Test (60 Seconds per Paired Kit)

Run [`factory_test_fixture.py`](factory_test_fixture.py) on the QC station PC:

```bash
python manufacturing/qa/factory_test_fixture.py --serial COM5 --serial-number BO-2026-0001
```

### Pass / Fail Test Sequence
| Step | Test | Pass Criteria |
|---|---|---|
| **1. Power & Current** | Power Hat via `3.0V` bench supply into `J3` (`SW1` ON); power Receiver via USB 5V | Hat idle current **`12–30 mA`**; Receiver blue `LED2` lit; zero thermal hotspots |
| **2. Receiver MIDI Output** | Press **`A + B`** on Receiver UUT | `C4–E4–G4` (6 MIDI messages: `90 3C`, `80 3C`, `90 40`, `80 40`, `90 43`, `80 43`) received cleanly on DIN-5 loopback / USB fixture; Green `LED1` flashes 6× |
| **3. 2.4 GHz Radio Link** | Place Hat UUT 1.0 m from Receiver | Receiver Row 4 RSSI bar lights **≥ 3 LEDs** within 1.5 s |
| **4. Trigger & Motion** | Plug test Chin Switch (`BO-HAR-001`) into Hat `J1`; tilt Hat left/right/up/down while pressing switch | Receiver emits ascending/descending Note On + deduplicated Note Off; `factory_test_fixture.py` logs `PASS` |
| **5. FSR Analog Path** | Plug test Velostat pad (`BO-HAR-002`) into `J1`, hold `A` → `FSR`, squeeze pad | Smooth Velocity & Channel Aftertouch (`0xD0`) stream logged |
| **6. Panic & Watchdog** | Hold note on Hat, press Receiver `SW_PANIC` (and test `J_FOOT`) | Immediate `Note Off` + `CC#123` + `CC#120` emitted |
| **7. Watchdog Failsafe** | Hold note on Hat, flip Hat `SW1` OFF | Receiver automatically emits `Note Off` + `CC#123` within **`2.5–3.0 s`** |

---

## 4. Serialization & Packaging Sign-Off
- `factory_test_fixture.py` automatically appends each unit's Serial Number, Timestamp, Test Result (`PASS`/`FAIL`), and Firmware Version to `qc_production_log.csv`.
- Affix printed QR/Serial sticker inside Receiver Base (`BO-MEC-001`) and on outer retail box sleeve before sealing.
