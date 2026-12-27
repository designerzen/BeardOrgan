"""Automated test suite for Beard Organ firmware (Hat + Receiver + Shared Protocol).

Uses a faithful mock of the BBC micro:bit MicroPython runtime (including the
real hardware constraint that read_digital() must precede set_pull()) so both
units can be tested end-to-end on desktop Python.
"""

import importlib
import sys
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "firmware" / "shared"))


class FakePin:
    NO_PULL = 0
    PULL_UP = 1
    PULL_DOWN = 2

    def __init__(self, name):
        self.name = name
        self.mode = None
        self.pull = self.NO_PULL
        self.digital_in = 1
        self.analog_in = 1023
        self.digital_out = 0

    def read_digital(self):
        self.mode = "digital_in"
        return self.digital_in

    def write_digital(self, val):
        self.mode = "digital_out"
        self.digital_out = 1 if val else 0

    def read_analog(self):
        self.mode = "analog_in"
        return self.analog_in

    def set_pull(self, pull):
        # Enforce actual micro:bit MicroPython hardware constraint!
        if self.mode != "digital_in":
            raise ValueError(f"Pin {self.name} in wrong mode (call read_digital first)")
        self.pull = pull


class FakeButton:
    def __init__(self):
        self.pressed = False
        self._was_pressed = False

    def press(self):
        self.pressed = True
        self._was_pressed = True

    def release(self):
        self.pressed = False

    def is_pressed(self):
        return self.pressed

    def was_pressed(self):
        val = self._was_pressed
        self._was_pressed = False
        return val


class FakeAccelerometer:
    def __init__(self):
        self.values = (0, 0, -1024)

    def get_values(self):
        return self.values


class FakeDisplay:
    def __init__(self):
        self.pixels = {}
        self.light_level = 150
        self.last_shown = None

    def clear(self):
        self.pixels.clear()

    def set_pixel(self, x, y, b):
        assert 0 <= x <= 4 and 0 <= y <= 4 and 0 <= b <= 9
        self.pixels[(x, y)] = b

    def show(self, val, delay=400, wait=True):
        self.last_shown = val

    def read_light_level(self):
        return self.light_level


class FakeUart:
    def __init__(self):
        self.config = None
        self.tx_log = []

    def init(self, **kwargs):
        self.config = kwargs

    def write(self, data):
        self.tx_log.append(bytes(data))


class FakeMicrophone:
    def __init__(self):
        self.level = 0

    def sound_level(self):
        return self.level


class FakeTouchLogo:
    def __init__(self):
        self.touched = False

    def is_touched(self):
        return self.touched


class FakeRadio:
    RATE_250KBIT = 0
    RATE_1MBIT = 1
    RATE_2MBIT = 2

    def __init__(self):
        self.enabled = False
        self.cfg = None
        self.queue = []
        self.rssi = -55

    def on(self):
        self.enabled = True

    def config(self, **kwargs):
        self.cfg = kwargs

    def send_bytes(self, data):
        self.queue.append((bytes(data), self.rssi, 0))

    def receive_full(self):
        if not self.queue:
            return None
        return self.queue.pop(0)


class MockRuntime:
    def __init__(self, with_v2=True):
        self.now_ms = 1000
        self.radio = FakeRadio()
        self.pin0 = FakePin("P0")
        self.pin1 = FakePin("P1")
        self.pin2 = FakePin("P2")
        self.button_a = FakeButton()
        self.button_b = FakeButton()
        self.accel = FakeAccelerometer()
        self.display = FakeDisplay()
        self.uart = FakeUart()
        self.mic = FakeMicrophone()
        self.logo = FakeTouchLogo()

        mb = types.ModuleType("microbit")
        mb.pin0 = self.pin0
        mb.pin1 = self.pin1
        mb.pin2 = self.pin2
        mb.button_a = self.button_a
        mb.button_b = self.button_b
        mb.accelerometer = self.accel
        mb.display = self.display
        mb.uart = self.uart
        mb.Image = types.SimpleNamespace(MUSIC_QUAVER="Q", TARGET="T")
        mb.running_time = lambda: self.now_ms
        mb.sleep = self._sleep
        if with_v2:
            mb.microphone = self.mic
            mb.pin_logo = self.logo

        sys.modules["microbit"] = mb
        sys.modules["radio"] = self.radio

    def _sleep(self, ms):
        self.now_ms += ms

    def advance(self, ms):
        self.now_ms += ms


def load_module(name, path):
    if name in sys.modules:
        del sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class TestProtocol(unittest.TestCase):
    def setUp(self):
        import midi_proto
        self.p = midi_proto

    def test_frame_roundtrip_and_corruption(self):
        msg = self.p.msg_note_on(0, 60, 110)
        frame = self.p.pack_frame(self.p.PKT_MIDI, msg, seq=42, hat_id=3)
        unpacked = self.p.unpack_frame(frame)
        self.assertEqual(unpacked, (3, self.p.PKT_MIDI, 42, msg))

        # Flip 1 bit -> must fail checksum
        bad = bytearray(frame)
        bad[-1] ^= 0x01
        self.assertIsNone(self.p.unpack_frame(bytes(bad)))

        # Wrong magic -> reject
        bad2 = bytearray(frame)
        bad2[0] = 0xAA
        self.assertIsNone(self.p.unpack_frame(bytes(bad2)))

    def test_midi_builders_and_validation(self):
        self.assertEqual(self.p.msg_note_on(0, 60, 127), bytes([0x90, 60, 127]))
        self.assertEqual(self.p.msg_note_off(2, 60, 0), bytes([0x82, 60, 0]))
        self.assertEqual(self.p.msg_program(1, 15), bytes([0xC1, 15]))
        self.assertEqual(self.p.msg_cc(0, 74, 99), bytes([0xB0, 74, 99]))
        # Pitch bend center = 8192 -> LSB=0x00, MSB=0x40
        self.assertEqual(self.p.msg_pitch_bend(0, 8192), bytes([0xE0, 0x00, 0x40]))
        # Clamping prevents invalid data bytes >= 128
        self.assertTrue(self.p.is_valid_midi_msg(self.p.msg_note_on(0, 999, 999)))
        self.assertFalse(self.p.is_valid_midi_msg(bytes([0x90, 60])))  # truncated
        self.assertFalse(self.p.is_valid_midi_msg(bytes([0x90, 0x80, 64])))  # invalid data MSB

    def test_scales_and_chords(self):
        # C4 Major scale step 0 = C4 (60), step 2 = E4 (64), step 4 = G4 (67)
        self.assertEqual(self.p.scale_note(0, 0, 4), 60)
        self.assertEqual(self.p.scale_note(0, 2, 4), 64)
        self.assertEqual(self.p.scale_note(0, 4, 4), 67)
        # C Major triad in octave 4
        self.assertEqual(self.p.diatonic_chord(0, 0, 4), (60, 64, 67))
        # C Major 7th
        self.assertEqual(self.p.diatonic_chord(0, 0, 4, add_seventh=True), (60, 64, 67, 71))


class TestEndToEnd(unittest.TestCase):
    def setUp(self):
        self.rt = MockRuntime(with_v2=True)
        self.hat_mod = load_module("hat_main", ROOT / "firmware" / "hat" / "main.py")
        self.rx_mod = load_module("rx_main", ROOT / "firmware" / "receiver" / "main.py")
        self.hat_mod.init_radio()
        self.hat = self.hat_mod.HatInstrument()
        self.hat.configure_trigger_pin()
        self.rx = self.rx_mod.MidiReceiver()
        self.rx.init_uart()

    def _pump(self, ticks=1, dt=20):
        for _ in range(ticks):
            self.rt.advance(dt)
            self.hat.step()
            self.rx.step()

    def test_hysteresis_prevents_boundary_jitter(self):
        q = self.hat_mod.HysteresisQuantizer(-40, 40, 8, hyst_ratio=0.25)
        # Move into bucket 4 (range 0..10)
        self.assertEqual(q.update(5.0), 4)
        # Slightly below boundary 0.0 (within hysteresis band -2.5..0) must stay in 4
        self.assertEqual(q.update(-1.5), 4)
        # Crossing past -2.5 switches cleanly to 3
        self.assertEqual(q.update(-3.0), 3)

    def test_gate_mode_chin_switch_and_deduplicated_note_off(self):
        # Neutral flat posture -> octave 4 (middle), press chin switch (P0 LOW)
        self.rt.pin0.digital_in = 0
        self._pump(3)
        note_ons = [m for m in self.rt.uart.tx_log if (m[0] & 0xF0) == 0x90]
        self.assertEqual(len(note_ons), 1)
        played_note = note_ons[0][1]

        # Release chin switch -> hat sends redundant Note Off twice; receiver must emit ONLY ONCE
        self.rt.pin0.digital_in = 1
        self._pump(2)
        note_offs = [m for m in self.rt.uart.tx_log if (m[0] & 0xF0) == 0x80 and m[1] == played_note]
        self.assertEqual(len(note_offs), 1)

    def test_pitch_changes_octave_and_roll_changes_note(self):
        # Tilt UP (looking up -> -Y in crown_up) -> higher octave
        self.rt.accel.values = (0, -650, -800)
        self._pump(15)
        self.rt.pin0.digital_in = 0
        self._pump(2)
        high_note = [m[1] for m in self.rt.uart.tx_log if (m[0] & 0xF0) == 0x90][-1]
        self.rt.pin0.digital_in = 1
        self._pump(2)

        # Tilt DOWN (chin tucked -> +Y in crown_up) -> lower octave
        self.rt.accel.values = (0, 650, -800)
        self._pump(15)
        self.rt.pin0.digital_in = 0
        self._pump(2)
        low_note = [m[1] for m in self.rt.uart.tx_log if (m[0] & 0xF0) == 0x90][-1]
        self.assertGreater(high_note, low_note + 12)

        # Release, level pitch, compare Left vs Right roll
        self.rt.pin0.digital_in = 1
        self._pump(2)
        self.rt.accel.values = (-650, 0, -800)
        self._pump(15)
        self.rt.pin0.digital_in = 0
        self._pump(2)
        left_note = [m[1] for m in self.rt.uart.tx_log if (m[0] & 0xF0) == 0x90][-1]

        self.rt.accel.values = (650, 0, -800)
        self._pump(15)
        right_note = [m[1] for m in self.rt.uart.tx_log if (m[0] & 0xF0) == 0x90][-1]
        self.assertGreater(right_note, left_note)

    def test_fsr_analog_trigger_and_aftertouch(self):
        self.hat.trig_mode = self.hat_mod.TRIG_FSR
        self.hat.configure_trigger_pin()
        # Unpressed (high resistance -> analog ~1020 with active-low pull-up)
        self.rt.pin0.analog_in = 1015
        self._pump(3)
        self.assertEqual(len(self.rt.uart.tx_log), 0)

        # Press chin pad firmly -> analog drops to 300
        self.rt.pin0.analog_in = 300
        self._pump(4)
        statuses = [m[0] & 0xF0 for m in self.rt.uart.tx_log]
        self.assertIn(0x90, statuses)  # Note On
        self.assertIn(0xD0, statuses)  # Channel Aftertouch

    def test_nod_mode_inertia_strike(self):
        self.hat.mode = self.hat_mod.MODE_NOD
        # Still -> no notes
        self._pump(3)
        self.assertEqual(len(self.rt.uart.tx_log), 0)
        # Sharp nod impulse
        self.rt.accel.values = (0, 900, -1500)
        self._pump(1)
        note_ons = [m for m in self.rt.uart.tx_log if (m[0] & 0xF0) == 0x90]
        self.assertEqual(len(note_ons), 1)
        # Hold expires after NOD_HOLD_MS -> Note Off emitted
        self.rt.accel.values = (0, 0, -1024)
        self._pump(25, dt=20)
        note_offs = [m for m in self.rt.uart.tx_log if (m[0] & 0xF0) == 0x80]
        self.assertEqual(len(note_offs), 1)

    def test_chord_arp_drum_and_cc_modes(self):
        # CHORD mode: 3 notes emitted on press
        self.hat.mode = self.hat_mod.MODE_CHORD
        self.rt.pin0.digital_in = 0
        self._pump(2)
        note_ons = [m for m in self.rt.uart.tx_log if (m[0] & 0xF0) == 0x90]
        self.assertEqual(len(note_ons), 3)
        self.rt.pin0.digital_in = 1
        self._pump(2)

        # DRUM mode: settle tilted left, then whip -> Snare on Channel 10 (0x99)
        self.hat.mode = self.hat_mod.MODE_DRUM
        self.rt.accel.values = (-600, 0, -850)
        self._pump(15)
        self.rt.uart.tx_log.clear()
        # Sharp whip impulse while tilted left
        self.rt.accel.values = (-1200, 300, -1400)
        self._pump(1)
        drum_hits = [m for m in self.rt.uart.tx_log if m[0] == 0x99]
        self.assertGreaterEqual(len(drum_hits), 1)
        self.assertEqual(drum_hits[0][1], self.hat_mod.DRUM_SNARE)

        # ARP mode: holding switch cycles multiple distinct chord notes over time
        self.rt.uart.tx_log.clear()
        self.hat.mode = self.hat_mod.MODE_ARP
        self.rt.accel.values = (0, 0, -1024)
        self._pump(10)
        self.rt.pin0.digital_in = 0
        self._pump(40, dt=20)
        arp_notes = [m[1] for m in self.rt.uart.tx_log if (m[0] & 0xF0) == 0x90]
        self.assertGreaterEqual(len(set(arp_notes)), 3)
        self.rt.pin0.digital_in = 1
        self._pump(2)

        # CC mode: emits CC messages (0xB0)
        self.rt.uart.tx_log.clear()
        self.hat.mode = self.hat_mod.MODE_CC
        self.rt.accel.values = (400, -300, -900)
        self._pump(5, dt=25)
        ccs = [m for m in self.rt.uart.tx_log if (m[0] & 0xF0) == 0xB0]
        self.assertGreaterEqual(len(ccs), 2)

    def test_legato_mode_and_receiver_panic_footswitch(self):
        self.hat.mode = self.hat_mod.MODE_LEGATO
        # Neutral center -> silent
        self.rt.accel.values = (0, 0, -1024)
        self._pump(5)
        self.assertEqual(len(self.rt.uart.tx_log), 0)

        # Tilt right past deadzone -> note plays automatically without pressing switch
        self.rt.accel.values = (550, 0, -850)
        self._pump(15)
        note_ons = [m for m in self.rt.uart.tx_log if (m[0] & 0xF0) == 0x90]
        self.assertGreaterEqual(len(note_ons), 1)

        # Press external panic footswitch on Receiver Pin 2 (LOW)
        self.rt.pin2.digital_in = 0
        self.rx.step()
        self.assertEqual(len(self.rx.active_notes[0]), 0)
        self.assertTrue(any(m == bytes([0xB0, 123, 0]) for m in self.rt.uart.tx_log))

    def test_mic_and_optical_triggers(self):
        # V2 Mic trigger
        self.hat.trig_mode = self.hat_mod.TRIG_MIC
        self.rt.mic.level = 120
        self._pump(2)
        self.assertTrue(any((m[0] & 0xF0) == 0x90 for m in self.rt.uart.tx_log))
        self.rt.mic.level = 10
        self._pump(2)

        # Optical trigger
        self.rt.uart.tx_log.clear()
        self.hat.trig_mode = self.hat_mod.TRIG_OPTICAL
        self.hat.ambient_light = 150
        self.rt.display.light_level = 60  # shadowed brim
        self._pump(3, dt=25)
        self.assertTrue(any((m[0] & 0xF0) == 0x90 for m in self.rt.uart.tx_log))

    def test_receiver_watchdog_prevents_stuck_notes(self):
        # Hat plays a note, then vanishes (battery dies — no more packets/heartbeats)
        self.rt.pin0.digital_in = 0
        self._pump(2)
        self.assertEqual(len(self.rx.active_notes[0]), 1)

        # Advance receiver ONLY past WATCHDOG_TIMEOUT_MS
        self.rt.advance(self.rx_mod.WATCHDOG_TIMEOUT_MS + 100)
        self.rx.step()
        self.assertEqual(len(self.rx.active_notes[0]), 0)
        # Verify Note Off and CC 123 (All Notes Off) were sent
        self.assertTrue(any((m[0] & 0xF0) == 0x80 for m in self.rt.uart.tx_log))
        self.assertTrue(any(m == bytes([0xB0, 123, 0]) for m in self.rt.uart.tx_log))

    def test_drone_mode_and_hat_channel_map(self):
        # Drone mode: press latches bass drone; tilt plays melody; second press releases drone
        self.hat.mode = self.hat_mod.MODE_DRONE
        self.rt.accel.values = (0, 0, -1024)
        self._pump(6)
        self.rt.uart.tx_log.clear()

        # First chin press -> latch bass drone
        self.rt.pin0.digital_in = 0
        self._pump(2)
        self.rt.pin0.digital_in = 1
        self._pump(2)
        self.assertTrue(self.hat.drone_latched)
        drone_n = self.hat.drone_note
        self.assertGreaterEqual(drone_n, 24)

        # Tilt right -> melody plays while drone stays active
        self.rt.accel.values = (600, 0, -820)
        self._pump(15)
        self.assertIn((0, drone_n), self.hat.active_notes)
        self.assertGreaterEqual(len(self.hat.active_notes), 2)

        # Second chin press -> releases drone cleanly
        self.rt.pin0.digital_in = 0
        self._pump(2)
        self.assertFalse(self.hat.drone_latched)
        self.assertNotIn((0, drone_n), self.hat.active_notes)

        # Verify Receiver USB modes ("usb" 0xAA-framed & "usb_raw" for HarmonEasy/Hairless)
        orig_mode = self.rx_mod.OUTPUT_MODE
        try:
            self.rx_mod.OUTPUT_MODE = "usb"
            self.rx.init_uart()
            self.assertEqual(self.rt.uart.config["baudrate"], 115200)
            self.rt.uart.tx_log.clear()
            self.rx.write_midi(bytes([0x90, 60, 100]), 5000)
            self.assertEqual(self.rt.uart.tx_log[-1], bytes([0xAA, 3, 0x90, 60, 100]))

            self.rx_mod.OUTPUT_MODE = "usb_raw"
            self.rx.init_uart()
            self.assertEqual(self.rt.uart.config["baudrate"], 115200)
            self.rt.uart.tx_log.clear()
            self.rx.write_midi(bytes([0x90, 60, 100]), 5050)
            self.assertEqual(self.rt.uart.tx_log[-1], bytes([0x90, 60, 100]))
        finally:
            self.rx_mod.OUTPUT_MODE = orig_mode
            self.rx.init_uart()

        # Verify Receiver HAT_CHANNEL_MAP + heartbeat telemetry
        self.rx_mod.HAT_CHANNEL_MAP[0] = 3
        try:
            self.rt.uart.tx_log.clear()
            self.hat.mode = self.hat_mod.MODE_GATE
            self.rt.pin0.digital_in = 0
            self._pump(35, dt=20)
            ch4_notes = [m for m in self.rt.uart.tx_log if m[0] == 0x93]
            self.assertGreaterEqual(len(ch4_notes), 1)
            self.assertIn(0, self.rx.hat_telemetry)
        finally:
            self.rx_mod.HAT_CHANNEL_MAP.clear()

    def test_standalone_bundles_and_presets_compile_and_load(self):
        import subprocess
        res = subprocess.run(
            [sys.executable, str(ROOT / "tools" / "bundle.py"), "--all"],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("hat_standalone.py", res.stdout)
        self.assertIn("receiver_standalone.py", res.stdout)
        self.assertIn("beard-organ-classic-beard-organ.py", res.stdout)

        hat_bundle = load_module("hat_standalone", ROOT / "dist" / "hat_standalone.py")
        rx_bundle = load_module("rx_standalone", ROOT / "dist" / "receiver_standalone.py")
        h = hat_bundle.HatInstrument()
        h.configure_trigger_pin()
        r = rx_bundle.MidiReceiver()
        r.init_uart()
        self.assertIsNotNone(h)
        self.assertIsNotNone(r)

        # Verify every generated preset compiles cleanly and compact builds fit micro:bit ~28KB flash
        for p in sorted((ROOT / "dist" / "presets").glob("*.py")):
            compile(p.read_text(encoding="utf-8"), str(p), "exec")
        for p in sorted((ROOT / "dist" / "compact").glob("*.py")):
            src = p.read_text(encoding="utf-8")
            compile(src, str(p), "exec")
            # micro:bit V2 / Universal filesystem max is 20,480 bytes (minus chunk metadata)
            self.assertLess(len(src.encode("utf-8")), 19800, f"{p.name} too large for micro:bit V2/Universal FS")

        # Also verify compact hat & receiver load and execute cleanly!
        hat_c = load_module("hat_compact", ROOT / "dist" / "compact" / "hat_compact.py")
        rx_c = load_module("rx_compact", ROOT / "dist" / "compact" / "receiver_compact.py")
        hc = hat_c.HatInstrument()
        hc.configure_trigger_pin()
        rc = rx_c.MidiReceiver()
        rc.init_uart()
        self.assertIsNotNone(hc)
        self.assertIsNotNone(rc)

    def test_manufacturing_pack_gerbers_bom_cpl_stls_and_qc_fixture(self):
        import csv
        import struct
        import subprocess
        import xml.etree.ElementTree as ET
        import zipfile

        subprocess.run([sys.executable, str(ROOT / "tools" / "generate_manufacturing.py")], check=True)
        subprocess.run([sys.executable, str(ROOT / "manufacturing" / "qa" / "factory_test_fixture.py"), "--self-test"], check=True)

        mfg = ROOT / "manufacturing"
        for board in ("hat-carrier", "receiver-midi"):
            bdir = mfg / "pcb" / board
            # Verify BOM and CPL parity (every CPL designator exists in BOM with valid LCSC C-code)
            with (bdir / "bom_jlcpcb.csv").open(encoding="utf-8") as f:
                bom = list(csv.DictReader(f))
            with (bdir / "cpl_jlcpcb.csv").open(encoding="utf-8") as f:
                cpl = list(csv.DictReader(f))
            bom_refs = {r["Designator"]: r["LCSC Part #"] for r in bom}
            self.assertGreaterEqual(len(bom), 10)
            for row in cpl:
                self.assertIn(row["Designator"], bom_refs)
                self.assertTrue(bom_refs[row["Designator"]].startswith("C"))

            # Verify RS-274X Gerbers & Excellon drill inside JLCPCB zip
            gzip = bdir / f"beard-organ-{board}-gerbers-jlcpcb.zip"
            self.assertTrue(gzip.exists())
            with zipfile.ZipFile(gzip) as zf:
                names = set(zf.namelist())
                self.assertEqual(len(names), 7)
                for n in names:
                    txt = zf.read(n).decode("utf-8")
                    if n.endswith(".drl"):
                        self.assertIn("M48", txt)
                        self.assertIn("M30", txt)
                        self.assertIn("C4.000", txt)  # 4.0mm micro:bit ring holes
                    else:
                        self.assertIn("%FSLAX46Y46*%", txt)
                        self.assertIn("M02*", txt)

            # Verify KiCad 8 PCB S-expression parentheses balance
            ktxt = (bdir / f"beard-organ-{board}.kicad_pcb").read_text(encoding="utf-8")
            self.assertEqual(ktxt.count("("), ktxt.count(")"))
            self.assertIn("kicad_pcb", ktxt)

        # Verify all 4 binary STL meshes have exact 84 + 50*tri_count byte layout
        stls = sorted((mfg / "mechanical" / "stl").glob("*.stl"))
        self.assertEqual(len(stls), 4)
        for stl in stls:
            raw = stl.read_bytes()
            tri_count = struct.unpack("<I", raw[80:84])[0]
            self.assertGreater(tri_count, 40)
            self.assertEqual(len(raw), 84 + 50 * tri_count)

        # Verify dimensioned harness SVG drawing parses cleanly
        ET.parse(str(mfg / "harness" / "harness-drawing.svg"))

    def test_repo_structure_clean_root_and_readmes(self):
        # Root must contain ONLY standard project metadata files (no stray scripts)
        allowed_root_files = {".gitignore", "LICENSE", "README.md", "package.json", "package-lock.json"}
        actual_root_files = {p.name for p in ROOT.iterdir() if p.is_file()}
        stray = actual_root_files - allowed_root_files
        self.assertEqual(stray, set(), f"Stray files in repo root: {stray}")

        # .github/README.md MUST NOT exist because GitHub prioritizes it over root README.md!
        self.assertFalse((ROOT / ".github" / "README.md").exists(), ".github/README.md overrides root README.md on GitHub!")

        # Every non-ignored directory (except .github itself) must have a non-empty README.md
        skip = {".git", "node_modules", "_site", "artifacts", "__pycache__", ".cache"}
        missing = []
        for d in sorted(ROOT.rglob("*")):
            if not d.is_dir():
                continue
            rel = d.relative_to(ROOT)
            if any(part in skip for part in rel.parts) or rel.as_posix() == ".github":
                continue
            readme = d / "README.md"
            if not readme.exists() or readme.stat().st_size == 0:
                missing.append(rel.as_posix())
        self.assertEqual(missing, [], f"Directories missing non-empty README.md: {missing}")


if __name__ == "__main__":
    unittest.main()
