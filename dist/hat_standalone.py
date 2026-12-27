# AUTO-GENERATED STANDALONE BUILD from firmware/hat/main.py
# Paste directly into https://python.microbit.org/ or flash with uflash/Thonny.

# Beard Organ - Hat Unit (Transmitter) Firmware
# Target: BBC micro:bit V1 & V2 (MicroPython)
#
# Turns any hat into a wireless MIDI instrument:
#   - Pitch (craning neck up / tucking chin down) -> Octave (C2..C6)
#   - Roll  (tilting ear left / right)            -> Note within scale
#   - Inertia (nods, snaps, shakes)               -> Velocity, strikes, drums, vibrato
#   - Pluggable trigger mechanisms on P0 / onboard sensors
#
# Controls on the hat micro:bit:
#   Short press A      : Cycle Control Mode (GAT / LEG / NOD / CHD / ARP / DRM / CC)
#   Short press B      : Cycle Musical Scale (MAJ / MIN / PMA / PMI / BLU / DOR / CHR)
#   Long hold A (1.2s) : Cycle Trigger Mechanism (SW / FSR / INR / AUT / MIC / OPT)
#   Long hold B (1.2s) : Cycle MIDI Channel (1..4)
#   Press A + B        : Calibrate neutral head posture + All Notes Off (Panic)
#   V2 Touch Logo      : Toggle Mute / Panic

import math
import radio
from microbit import (
    Image,
    accelerometer,
    button_a,
    button_b,
    display,
    pin0,
    pin1,
    pin2,
    running_time,
    sleep,
)

# Optional micro:bit V2 peripherals (safe fallback on V1)
try:
    from microbit import microphone as _MIC
except ImportError:
    _MIC = None

try:
    from microbit import pin_logo as _LOGO
except ImportError:
    _LOGO = None

try:
    import neopixel as _NEOPIXEL
except ImportError:
    _NEOPIXEL = None

try:
    import music as _MUSIC
except ImportError:
    _MUSIC = None

# =====================================================================
# INLINED SHARED PROTOCOL (from firmware/shared/midi_proto.py)
# =====================================================================

# Beard Organ - Shared MIDI & Radio Protocol Library
# Compatible with BBC micro:bit V1 and V2 (MicroPython)
# Also importable in desktop CPython for testing.

MAGIC = 0xB0

# Packet types (4-bit, 0x0 - 0xF)
PKT_MIDI = 0x01
PKT_HEARTBEAT = 0x02
PKT_PANIC = 0x03
PKT_SYNC = 0x04

# Default radio settings (compatible with original group=202, channel=7)
RADIO_CHANNEL = 7
RADIO_GROUP = 202
RADIO_ADDRESS = 0x75626974
RADIO_POWER = 6
RADIO_LENGTH = 16
RADIO_QUEUE = 16

# MIDI status high nibbles
MIDI_NOTE_OFF = 0x80
MIDI_NOTE_ON = 0x90
MIDI_POLY_AT = 0xA0
MIDI_CC = 0xB0
MIDI_PROGRAM = 0xC0
MIDI_CHAN_AT = 0xD0
MIDI_PITCH_BEND = 0xE0

# Common MIDI CC numbers
CC_MOD_WHEEL = 1
CC_VOLUME = 7
CC_EXPRESSION = 11
CC_SUSTAIN = 64
CC_FILTER_CUTOFF = 74
CC_ALL_SOUND_OFF = 120
CC_RESET_ALL = 121
CC_ALL_NOTES_OFF = 123

# General MIDI Drum Notes (Channel 10 -> zero-indexed channel 9)
DRUM_CHANNEL = 9
DRUM_KICK = 36       # C2 Bass Drum 1
DRUM_SNARE = 38      # D2 Acoustic Snare
DRUM_CLOSED_HH = 42  # F#2 Closed Hi-Hat
DRUM_OPEN_HH = 46    # A#2 Open Hi-Hat
DRUM_LOW_TOM = 45    # A2 Low Tom
DRUM_MID_TOM = 47    # B2 Low-Mid Tom
DRUM_CRASH = 49      # C#3 Crash Cymbal 1
DRUM_RIDE = 51       # D#3 Ride Cymbal 1

# Musical scales: (short_name, semitone_offsets)
# 8-step scales map cleanly across left-to-right head tilt.
SCALES = (
    ("MAJ", (0, 2, 4, 5, 7, 9, 11, 12)),
    ("MIN", (0, 2, 3, 5, 7, 8, 10, 12)),
    ("PMA", (0, 2, 4, 7, 9, 12, 14, 16)),
    ("PMI", (0, 3, 5, 7, 10, 12, 15, 17)),
    ("BLU", (0, 3, 5, 6, 7, 10, 12, 15)),
    ("DOR", (0, 2, 3, 5, 7, 9, 10, 12)),
    ("CHR", (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12)),
)

# Control mode IDs
MODE_GATE = 0     # Classic chin/trigger switch organ
MODE_LEGATO = 1   # Hands-free continuous tilt (center deadzone = rest)
MODE_NOD = 2      # Inertia strike: tilt to aim, nod sharply to trigger
MODE_CHORD = 3    # Diatonic triads / 7ths from scale degree
MODE_ARP = 4      # Arpeggiator pulsed while gated
MODE_DRUM = 5     # Directional headbang drumkit (MIDI Ch 10)
MODE_CC = 6       # Wireless 3D MIDI expression controller (no notes)
MODE_DRONE = 7    # Organ pedal-point drone + tilt melody above

MODE_NAMES = ("GAT", "LEG", "NOD", "CHD", "ARP", "DRM", "CC", "DRN")

# General MIDI Program presets (0-indexed GM patch numbers)
GM_PRESETS = (
    ("ORG", 19),  # Church Organ
    ("SAW", 81),  # Lead 2 (sawtooth)
    ("PAD", 89),  # Pad 2 (warm)
    ("EPN", 4),   # Electric Piano 1
    ("MRB", 12),  # Marimba
    ("BRS", 61),  # Brass Section
    ("CHR", 52),  # Choir Aahs
    ("BAS", 38),  # Synth Bass 1
)

# Trigger mechanism IDs
TRIG_SWITCH = 0   # Digital switch / conductive chin strap on P0 (active LOW)
TRIG_FSR = 1      # Analog Velostat / FSR pressure pad on P0 (velocity + AT)
TRIG_INERTIA = 2  # Pure accelerometer nod/snap (zero external parts)
TRIG_AUTO = 3     # Tilt outside neutral deadzone gates notes automatically
TRIG_MIC = 4      # micro:bit V2 built-in microphone (breath/hum/click)
TRIG_OPTICAL = 5  # Built-in LED light sensor / brim shadow gate

TRIG_NAMES = ("SW", "FSR", "INR", "AUT", "MIC", "OPT")


def clamp(val, lo, hi):
    if val < lo:
        return lo
    if val > hi:
        return hi
    return val


def msg_note_on(chan, note, vel):
    return bytes((
        MIDI_NOTE_ON | (chan & 0x0F),
        clamp(int(note), 0, 127),
        clamp(int(vel), 0, 127),
    ))


def msg_note_off(chan, note, vel=0):
    return bytes((
        MIDI_NOTE_OFF | (chan & 0x0F),
        clamp(int(note), 0, 127),
        clamp(int(vel), 0, 127),
    ))


def msg_cc(chan, cc, val):
    return bytes((
        MIDI_CC | (chan & 0x0F),
        clamp(int(cc), 0, 127),
        clamp(int(val), 0, 127),
    ))


def msg_program(chan, prog):
    return bytes((
        MIDI_PROGRAM | (chan & 0x0F),
        clamp(int(prog), 0, 127),
    ))


def msg_chan_aftertouch(chan, pressure):
    return bytes((
        MIDI_CHAN_AT | (chan & 0x0F),
        clamp(int(pressure), 0, 127),
    ))


def msg_pitch_bend(chan, value_14bit):
    v = clamp(int(value_14bit), 0, 16383)
    lsb = v & 0x7F
    msb = (v >> 7) & 0x7F
    return bytes((MIDI_PITCH_BEND | (chan & 0x0F), lsb, msb))


def msg_all_notes_off(chan):
    return msg_cc(chan, CC_ALL_NOTES_OFF, 0)


def msg_all_sound_off(chan):
    return msg_cc(chan, CC_ALL_SOUND_OFF, 0)


def expected_midi_len(status_byte):
    """Return expected byte count for a MIDI channel voice status byte, or 0."""
    hi = status_byte & 0xF0
    if hi == MIDI_PROGRAM or hi == MIDI_CHAN_AT:
        return 2
    if hi in (MIDI_NOTE_OFF, MIDI_NOTE_ON, MIDI_POLY_AT, MIDI_CC, MIDI_PITCH_BEND):
        return 3
    return 0


def is_valid_midi_msg(data):
    """Validate that a byte sequence is a well-formed 2- or 3-byte MIDI message."""
    if not data:
        return False
    status = data[0]
    if (status & 0x80) == 0:
        return False
    want = expected_midi_len(status)
    if want == 0 or len(data) != want:
        return False
    for i in range(1, want):
        if data[i] & 0x80:
            return False
    return True


def pack_frame(pkt_type, payload, seq=0, hat_id=0):
    """Pack a framed radio packet with magic header, sequence byte, and XOR checksum.

    Layout:
      [0] MAGIC (0xB0)
      [1] (hat_id << 4) | (pkt_type & 0x0F)
      [2] seq & 0xFF
      [3] payload length (0..11)
      [4..4+plen-1] payload
      [4+plen] XOR checksum of bytes 0..3+plen
    """
    if payload is None:
        payload = b""
    plen = len(payload)
    if plen > 11:
        raise ValueError("Payload exceeds 11 bytes")
    hdr_id = ((hat_id & 0x0F) << 4) | (pkt_type & 0x0F)
    seq_b = seq & 0xFF
    out = bytearray(5 + plen)
    out[0] = MAGIC
    out[1] = hdr_id
    out[2] = seq_b
    out[3] = plen
    chk = MAGIC ^ hdr_id ^ seq_b ^ plen
    for i in range(plen):
        b = payload[i]
        out[4 + i] = b
        chk ^= b
    out[4 + plen] = chk
    return bytes(out)


def unpack_frame(raw):
    """Unpack and verify a framed radio packet.

    Returns (hat_id, pkt_type, seq, payload_bytes) or None if invalid/corrupt.
    """
    if not raw or len(raw) < 5:
        return None
    if raw[0] != MAGIC:
        return None
    plen = raw[3]
    if len(raw) != 5 + plen:
        return None
    chk = 0
    for i in range(4 + plen):
        chk ^= raw[i]
    if chk != raw[4 + plen]:
        return None
    hat_id = (raw[1] >> 4) & 0x0F
    pkt_type = raw[1] & 0x0F
    seq = raw[2]
    payload = bytes(raw[4:4 + plen])
    return (hat_id, pkt_type, seq, payload)


def scale_note(scale_idx, step_idx, octave, root_offset=0):
    """Compute a MIDI note number from scale index, step index, octave, and root."""
    _, steps = SCALES[scale_idx % len(SCALES)]
    n_steps = len(steps)
    extra_oct = 0
    idx = step_idx
    while idx < 0:
        idx += n_steps - 1
        extra_oct -= 1
    while idx >= n_steps:
        idx -= n_steps - 1
        extra_oct += 1
    semitone = steps[idx]
    midi_note = (octave + 1 + extra_oct) * 12 + root_offset + semitone
    return clamp(midi_note, 0, 127)


def diatonic_chord(scale_idx, degree, octave, root_offset=0, add_seventh=False):
    """Return a tuple of 3 (or 4) MIDI notes forming a diatonic chord in the scale."""
    _, steps = SCALES[scale_idx % len(SCALES)]
    # Use unique scale degrees (exclude trailing octave duplicate if present)
    base_len = len(steps) - 1 if len(steps) > 1 and steps[-1] == 12 else len(steps)
    intervals = (0, 2, 4, 6) if add_seventh else (0, 2, 4)
    notes = []
    for iv in intervals:
        raw_idx = degree + iv
        oct_shift = raw_idx // base_len
        deg_in_oct = raw_idx % base_len
        midi_n = (octave + 1 + oct_shift) * 12 + root_offset + steps[deg_in_oct]
        notes.append(clamp(midi_n, 0, 127))
    return tuple(notes)


# =====================================================================
# USER CONFIGURATION
# =====================================================================

HAT_ID = 0                # Unique ID (0..15) for multi-hat ensembles
MIDI_CHANNEL = 0          # Default MIDI channel (0 = Ch 1, 1 = Ch 2, ...)
MIDI_PROGRAM = -1         # Optional GM Program Change on boot (-1 = disabled, 0..127)
ROOT_NOTE_OFFSET = 0      # 0=C, 2=D, 4=E, 5=F, 7=G, 9=A, 11=B

# Optional visual & local audio extras
ENABLE_NEOPIXEL = False   # Set True if 1..3 WS2812B LEDs are wired to Pin 1
NEOPIXEL_COUNT = 3
ENABLE_LOCAL_AUDIO = False  # Set True on micro:bit V2 to preview notes on built-in speaker

# Mounting orientation inside the hat:
#   "crown_up"       : Flat in top crown, LEDs facing UP, edge connector toward brim
#   "crown_down"     : Flat in top crown, LEDs facing DOWN (into head), edge connector forward
#   "front_vertical" : Vertical on forehead/front band, LEDs facing OUTWARD, edge connector DOWN
MOUNT_ORIENTATION = "crown_up"
INVERT_PITCH = False
INVERT_ROLL = False

# Motion ranges (degrees from calibrated neutral)
ROLL_MIN_DEG = -40        # Full left head tilt
ROLL_MAX_DEG = 40         # Full right head tilt
PITCH_MIN_DEG = -32       # Chin tucked down -> lowest octave
PITCH_MAX_DEG = 32        # Neck craned up   -> highest octave

OCTAVE_MIN = 2            # Lowest octave (C2 = MIDI 36)
OCTAVE_MAX = 6            # Highest octave (C6 = MIDI 84)

# Deadzone for LEGATO / AUTO modes (degrees from neutral = silence)
DEADZONE_ROLL_DEG = 10
DEADZONE_PITCH_DEG = 10

# Default startup mode, scale, and trigger mechanism
DEFAULT_MODE = MODE_GATE
DEFAULT_SCALE = 0         # 0 = Major (SCALES index)
DEFAULT_TRIGGER = TRIG_SWITCH

# Analog FSR / Velostat chin pad settings (TRIG_FSR on Pin 0)
# FSR_ACTIVE_LOW=True  -> 3V -> 10k resistor -> P0 -> FSR/Velostat -> GND
# FSR_ACTIVE_LOW=False -> 3V -> FSR/Velostat -> P0 -> 10k resistor -> GND
FSR_ACTIVE_LOW = True
FSR_ON_THRESH = 140       # Normalized pressure (0..1023) to trigger Note On
FSR_OFF_THRESH = 95       # Lower threshold for Note Off hysteresis

# Inertia / Nod trigger tuning (milli-g)
NOD_JERK_THRESH = 680     # Combined acceleration delta to trigger a strike
NOD_DYN_THRESH = 360      # Deviation from 1g (1024 mg)
NOD_COOLDOWN_MS = 150     # Refractory period to prevent double strikes
NOD_HOLD_MS = 420         # Auto-release duration in inertia strike mode

# V2 Microphone trigger thresholds (0..255)
MIC_ON_THRESH = 55
MIC_OFF_THRESH = 35

# Optical / brim shadow trigger (0..255 light level drop below ambient)
OPTICAL_DROP_THRESH = 35

# Continuous expression & pitch-bend options
ENABLE_VIBRATO_BEND = True  # Subtle pitch-bend wobble in GATE mode when holding a note
GATE_ALLOW_SLIDE = True     # True = tilting while holding switch plays new notes cleanly

# Loop & telemetry timing (ms)
LOOP_PERIOD_MS = 20
HEARTBEAT_MS = 600
CC_INTERVAL_MS = 40
LONG_PRESS_MS = 1100

# =====================================================================
# SIGNAL PROCESSING HELPERS
# =====================================================================


class HysteresisQuantizer:
    """Maps a continuous angle to discrete steps 0..(count-1) without boundary jitter."""

    def __init__(self, lo, hi, count, hyst_ratio=0.22):
        self.lo = lo
        self.hi = hi
        self.count = count
        self.hyst_ratio = hyst_ratio
        self.current = count // 2

    def configure(self, count):
        if count != self.count:
            self.count = count
            self.current = clamp(self.current, 0, count - 1)

    def update(self, val):
        if self.count <= 1:
            self.current = 0
            return 0
        span = float(self.hi - self.lo)
        if span <= 0:
            return self.current
        step_w = span / self.count
        hyst = step_w * self.hyst_ratio
        pos = (val - self.lo) / step_w
        idx = int(pos)
        idx = clamp(idx, 0, self.count - 1)

        if idx > self.current:
            boundary = self.lo + (self.current + 1) * step_w + hyst
            if val >= boundary:
                self.current = idx
        elif idx < self.current:
            boundary = self.lo + self.current * step_w - hyst
            if val <= boundary:
                self.current = idx
        return self.current


def orient_axes(ax, ay, az):
    """Normalize raw micro:bit accelerometer values into head frame (rx, ry, rz).

    Output convention:
      rx > 0 : right ear tilted down (roll right)
      ry > 0 : looking down / chin tucked
      rz < 0 : gravity pointing down through head
    """
    if MOUNT_ORIENTATION == "crown_down":
        return (-ax, ay, -az)
    if MOUNT_ORIENTATION == "front_vertical":
        # Vertical on forehead: +X is left/right, +Y points down (gravity), +Z points into head
        return (ax, -az, -ay)
    # Default: "crown_up"
    return (ax, ay, az)


def compute_pitch_roll(rx, ry, rz):
    """Return (pitch_deg, roll_deg) where +pitch = looking UP, +roll = tilting RIGHT."""
    roll = math.degrees(math.atan2(rx, math.sqrt(ry * ry + rz * rz) + 1e-6))
    pitch = math.degrees(math.atan2(-ry, math.sqrt(rx * rx + rz * rz) + 1e-6))
    if INVERT_ROLL:
        roll = -roll
    if INVERT_PITCH:
        pitch = -pitch
    return (pitch, roll)


# =====================================================================
# HAT INSTRUMENT CONTROLLER
# =====================================================================


class HatInstrument:
    def __init__(self):
        self.mode = DEFAULT_MODE
        self.scale_idx = DEFAULT_SCALE
        self.trig_mode = DEFAULT_TRIGGER
        self.channel = MIDI_CHANNEL
        self.muted = False

        # Calibration offsets
        self.zero_pitch = 0.0
        self.zero_roll = 0.0
        self.ambient_light = 120

        # Filtered posture state
        self.f_pitch = 0.0
        self.f_roll = 0.0
        self.prev_ax = 0
        self.prev_ay = 0
        self.prev_az = -1024

        # Hysteresis quantizers for octave and scale note
        self.oct_q = HysteresisQuantizer(
            PITCH_MIN_DEG, PITCH_MAX_DEG, OCTAVE_MAX - OCTAVE_MIN + 1, 0.25
        )
        self.note_q = HysteresisQuantizer(
            ROLL_MIN_DEG, ROLL_MAX_DEG, len(SCALES[self.scale_idx][1]), 0.22
        )

        # Active note tracking: list of (chan, note)
        self.active_notes = []
        self.last_note = -1

        # Trigger & timing state
        self.seq = 0
        self.trig_active = False
        self.trig_pressure = 0      # 0..127 normalized expression
        self.nod_release_at = 0
        self.last_nod_at = 0
        self.last_drum_at = 0
        self.last_hb_at = 0
        self.last_cc_at = 0
        self.last_light_at = 0
        self.cached_light = 120

        # Arpeggiator & Drone state
        self.arp_step = 0
        self.arp_next_at = 0
        self.drone_latched = False
        self.drone_note = -1
        self.drone_melody_note = -1

        # Optional NeoPixel brim strip on Pin 1
        self.np = None
        if ENABLE_NEOPIXEL and _NEOPIXEL is not None:
            try:
                self.np = _NEOPIXEL.NeoPixel(pin1, NEOPIXEL_COUNT)
            except Exception:
                self.np = None

        # Cached CC values to suppress redundant traffic
        self.last_cc_vals = {}
        self.last_bend = 8192

        # Button long-press tracking
        self._a_down_at = 0
        self._b_down_at = 0
        self._a_long_fired = False
        self._b_long_fired = False
        self._ab_handled = False
        self._logo_was_touched = False

        # Brief HUD banner timer
        self._hud_until = 0

    # --- Radio & MIDI Transport ---

    def _next_seq(self):
        self.seq = (self.seq + 1) & 0xFF
        return self.seq

    def send_midi(self, payload, redundant=False):
        if not payload:
            return
        s = self._next_seq()
        frame = pack_frame(PKT_MIDI, payload, seq=s, hat_id=HAT_ID)
        radio.send_bytes(frame)
        if redundant:
            # Redundant send with same seq (receiver deduplicates) for reliable Note Off
            sleep(2)
            radio.send_bytes(frame)

    def send_panic(self):
        self.release_all_notes()
        s = self._next_seq()
        frame = pack_frame(PKT_PANIC, bytes((self.channel,)), seq=s, hat_id=HAT_ID)
        radio.send_bytes(frame)
        sleep(2)
        radio.send_bytes(frame)

    def send_heartbeat(self, now):
        if now - self.last_hb_at < HEARTBEAT_MS:
            return
        self.last_hb_at = now
        flags = (1 if self.muted else 0) | ((self.trig_mode & 0x07) << 1)
        payload = bytes((self.mode & 0xFF, self.scale_idx & 0xFF, self.channel & 0x0F, flags))
        frame = pack_frame(PKT_HEARTBEAT, payload, seq=self._next_seq(), hat_id=HAT_ID)
        radio.send_bytes(frame)

    def send_cc_filtered(self, chan, cc, val):
        v = clamp(int(val), 0, 127)
        key = (chan, cc)
        prev = self.last_cc_vals.get(key, -99)
        if abs(v - prev) >= 2 or (v in (0, 127) and v != prev):
            self.last_cc_vals[key] = v
            self.send_midi(msg_cc(chan, cc, v))

    # --- Voice / Active Note Management ---

    def play_notes(self, chan, notes, velocity):
        if self.muted:
            return
        vel = clamp(velocity, 1, 127)
        for n in notes:
            self.send_midi(msg_note_on(chan, n, vel))
            if (chan, n) not in self.active_notes:
                self.active_notes.append((chan, n))
        if ENABLE_LOCAL_AUDIO and _MUSIC is not None and notes:
            freq = int(440.0 * (2.0 ** ((notes[-1] - 69) / 12.0)))
            try:
                _MUSIC.pitch(clamp(freq, 40, 4000), -1, wait=False)
            except Exception:
                pass

    def release_all_notes(self):
        if not self.active_notes:
            self.drone_latched = False
            self.drone_note = -1
            self.drone_melody_note = -1
            return
        for chan, n in self.active_notes:
            self.send_midi(msg_note_off(chan, n, 0), redundant=True)
        self.active_notes = []
        self.last_note = -1
        self.drone_latched = False
        self.drone_note = -1
        self.drone_melody_note = -1
        if ENABLE_LOCAL_AUDIO and _MUSIC is not None:
            try:
                _MUSIC.stop()
            except Exception:
                pass
        if self.last_bend != 8192:
            self.last_bend = 8192
            self.send_midi(msg_pitch_bend(self.channel, 8192))

    # --- Trigger Pin Setup & Sensing ---

    def configure_trigger_pin(self):
        # micro:bit MicroPython requires read_digital() before set_pull()
        if self.trig_mode == TRIG_SWITCH:
            pin0.read_digital()
            pin0.set_pull(pin0.PULL_UP)
        elif self.trig_mode == TRIG_FSR:
            pin0.read_digital()
            pin0.set_pull(pin0.NO_PULL)
            pin0.read_analog()

    def read_trigger(self, now, pitch_deg, roll_deg, dyn, jerk):
        """Return (active: bool, struck: bool, velocity: int, pressure: int)."""
        vel_inertia = clamp(70 + (dyn + jerk) // 22, 40, 127)

        if self.trig_mode == TRIG_SWITCH:
            pressed = pin0.read_digital() == 0
            struck = pressed and not self.trig_active
            self.trig_active = pressed
            return (pressed, struck, clamp(96 + dyn // 18, 60, 127), 100 if pressed else 0)

        if self.trig_mode == TRIG_FSR:
            raw = pin0.read_analog()
            pressure_raw = (1023 - raw) if FSR_ACTIVE_LOW else raw
            was = self.trig_active
            if not was and pressure_raw >= FSR_ON_THRESH:
                self.trig_active = True
            elif was and pressure_raw <= FSR_OFF_THRESH:
                self.trig_active = False
            span = max(1, 1023 - FSR_OFF_THRESH)
            expr = clamp(((pressure_raw - FSR_OFF_THRESH) * 127) // span, 0, 127)
            vel = clamp(42 + (expr * 85) // 127, 42, 127)
            return (self.trig_active, self.trig_active and not was, vel, expr)

        if self.trig_mode == TRIG_INERTIA:
            struck = False
            if (jerk >= NOD_JERK_THRESH or dyn >= NOD_DYN_THRESH) and (
                now - self.last_nod_at >= NOD_COOLDOWN_MS
            ):
                struck = True
                self.last_nod_at = now
                self.nod_release_at = now + NOD_HOLD_MS
            active = now < self.nod_release_at
            self.trig_active = active
            return (active, struck, vel_inertia, vel_inertia if active else 0)

        if self.trig_mode == TRIG_AUTO:
            outside = (
                abs(roll_deg) >= DEADZONE_ROLL_DEG
                or abs(pitch_deg) >= DEADZONE_PITCH_DEG
            )
            struck = outside and not self.trig_active
            self.trig_active = outside
            return (outside, struck, vel_inertia, 90 if outside else 0)

        if self.trig_mode == TRIG_MIC:
            if _MIC is None:
                self.trig_active = False
                return (False, False, 0, 0)
            lvl = _MIC.sound_level()
            was = self.trig_active
            if not was and lvl >= MIC_ON_THRESH:
                self.trig_active = True
            elif was and lvl <= MIC_OFF_THRESH:
                self.trig_active = False
            expr = clamp(((lvl - MIC_OFF_THRESH) * 127) // max(1, 220 - MIC_OFF_THRESH), 0, 127)
            vel = clamp(45 + (expr * 82) // 127, 45, 127)
            return (self.trig_active, self.trig_active and not was, vel, expr)

        if self.trig_mode == TRIG_OPTICAL:
            # Sample LED matrix light every 40ms to keep display visible
            if now - self.last_light_at >= 40:
                self.last_light_at = now
                self.cached_light = display.read_light_level()
            drop = self.ambient_light - self.cached_light
            was = self.trig_active
            active = drop >= OPTICAL_DROP_THRESH
            self.trig_active = active
            expr = clamp((drop * 127) // max(1, self.ambient_light), 0, 127)
            return (active, active and not was, clamp(65 + expr // 2, 50, 127), expr)

        return (False, False, 0, 0)

    # --- Calibration & UI Buttons ---

    def calibrate(self, now):
        ax, ay, az = accelerometer.get_values()
        rx, ry, rz = orient_axes(ax, ay, az)
        pitch, roll = compute_pitch_roll(rx, ry, rz)
        self.zero_pitch = pitch
        self.zero_roll = roll
        self.f_pitch = 0.0
        self.f_roll = 0.0
        self.ambient_light = max(40, display.read_light_level())
        self.send_panic()
        self._flash_banner("CAL", now)

    def _flash_banner(self, text, now):
        display.show(text[0] if len(text) == 1 else text, delay=220, wait=False)
        self._hud_until = now + max(450, len(text) * 260)

    def poll_buttons(self, now):
        a = button_a.is_pressed()
        b = button_b.is_pressed()

        # Both buttons pressed -> Calibrate + Panic
        if a and b:
            if not self._ab_handled:
                self._ab_handled = True
                self._a_long_fired = True
                self._b_long_fired = True
                self.calibrate(now)
            return
        if not a and not b:
            self._ab_handled = False

        # Button A: short = Mode, long = Trigger mechanism
        if a:
            if self._a_down_at == 0:
                self._a_down_at = now
                self._a_long_fired = False
            elif not self._a_long_fired and (now - self._a_down_at) >= LONG_PRESS_MS:
                self._a_long_fired = True
                self.release_all_notes()
                self.trig_mode = (self.trig_mode + 1) % len(TRIG_NAMES)
                if self.trig_mode == TRIG_MIC and _MIC is None:
                    self.trig_mode = (self.trig_mode + 1) % len(TRIG_NAMES)
                self.configure_trigger_pin()
                self._flash_banner(TRIG_NAMES[self.trig_mode], now)
        elif self._a_down_at != 0:
            if not self._a_long_fired:
                self.release_all_notes()
                self.mode = (self.mode + 1) % len(MODE_NAMES)
                self._flash_banner(MODE_NAMES[self.mode], now)
            self._a_down_at = 0
            self._a_long_fired = False

        # Button B: short = Scale, long = MIDI Channel (1..4)
        if b:
            if self._b_down_at == 0:
                self._b_down_at = now
                self._b_long_fired = False
            elif not self._b_long_fired and (now - self._b_down_at) >= LONG_PRESS_MS:
                self._b_long_fired = True
                self.release_all_notes()
                self.channel = (self.channel + 1) % 4
                self._flash_banner("C" + str(self.channel + 1), now)
        elif self._b_down_at != 0:
            if not self._b_long_fired:
                self.release_all_notes()
                self.scale_idx = (self.scale_idx + 1) % len(SCALES)
                self.note_q.configure(len(SCALES[self.scale_idx][1]))
                self._flash_banner(SCALES[self.scale_idx][0], now)
            self._b_down_at = 0
            self._b_long_fired = False

        # Optional V2 Touch Logo -> Mute / Panic toggle
        if _LOGO is not None:
            touched = _LOGO.is_touched()
            if touched and not self._logo_was_touched:
                self.muted = not self.muted
                if self.muted:
                    self.send_panic()
                    self._flash_banner("X", now)
                else:
                    self._flash_banner("O", now)
            self._logo_was_touched = touched

    # --- Control Mode Handlers ---

    def _handle_gate_mode(self, now, active, struck, note, vel, pressure, roll_deg):
        if active:
            if not self.active_notes:
                self.play_notes(self.channel, (note,), vel)
                self.last_note = note
            elif GATE_ALLOW_SLIDE and note != self.last_note:
                # Smooth legato transition: new Note On then old Note Off
                old_notes = list(self.active_notes)
                self.play_notes(self.channel, (note,), vel)
                for ch, old_n in old_notes:
                    if old_n != note:
                        self.send_midi(msg_note_off(ch, old_n, 0), redundant=True)
                        if (ch, old_n) in self.active_notes:
                            self.active_notes.remove((ch, old_n))
                self.last_note = note

            # Expression / Aftertouch when using continuous trigger (FSR/MIC/OPT)
            if now - self.last_cc_at >= CC_INTERVAL_MS:
                self.last_cc_at = now
                if self.trig_mode in (TRIG_FSR, TRIG_MIC, TRIG_OPTICAL):
                    self.send_cc_filtered(self.channel, CC_EXPRESSION, pressure)
                    self.send_midi(msg_chan_aftertouch(self.channel, pressure))
                if ENABLE_VIBRATO_BEND and not GATE_ALLOW_SLIDE:
                    bend = clamp(8192 + int(roll_deg * 80), 0, 16383)
                    if abs(bend - self.last_bend) >= 64:
                        self.last_bend = bend
                        self.send_midi(msg_pitch_bend(self.channel, bend))
        else:
            self.release_all_notes()

    def _handle_legato_mode(self, now, active, note, vel, pitch_deg, roll_deg):
        # Continuous tilt plays whenever outside neutral deadzone; switch acts as Hold!
        outside = (
            abs(roll_deg) >= DEADZONE_ROLL_DEG
            or abs(pitch_deg) >= DEADZONE_PITCH_DEG
        )
        if active and self.trig_mode == TRIG_SWITCH:
            # Chin switch freezes / holds current note while moving head for vibrato!
            if self.active_notes and now - self.last_cc_at >= CC_INTERVAL_MS:
                self.last_cc_at = now
                mod = clamp(int(abs(roll_deg) * 2.5), 0, 127)
                self.send_cc_filtered(self.channel, CC_MOD_WHEEL, mod)
            return

        if outside:
            if not self.active_notes:
                self.play_notes(self.channel, (note,), vel)
                self.last_note = note
            elif note != self.last_note:
                old_notes = list(self.active_notes)
                self.play_notes(self.channel, (note,), vel)
                for ch, old_n in old_notes:
                    if old_n != note:
                        self.send_midi(msg_note_off(ch, old_n, 0), redundant=True)
                        if (ch, old_n) in self.active_notes:
                            self.active_notes.remove((ch, old_n))
                self.last_note = note
        else:
            self.release_all_notes()

    def _handle_nod_mode(self, now, active, note, dyn, jerk):
        # Tilt aims note; sharp nod/snap strikes! Optional chin switch = sustain pedal.
        if self.trig_mode == TRIG_SWITCH:
            if active or self.last_cc_vals.get((self.channel, CC_SUSTAIN), 0) != 0:
                self.send_cc_filtered(self.channel, CC_SUSTAIN, 127 if active else 0)

        if (jerk >= NOD_JERK_THRESH or dyn >= NOD_DYN_THRESH) and (
            now - self.last_nod_at >= NOD_COOLDOWN_MS
        ):
            self.last_nod_at = now
            self.nod_release_at = now + NOD_HOLD_MS
            self.release_all_notes()
            vel = clamp(50 + (dyn + jerk) // 18, 50, 127)
            self.play_notes(self.channel, (note,), vel)
            self.last_note = note
        elif self.active_notes and now >= self.nod_release_at:
            self.release_all_notes()

    def _handle_chord_mode(self, active, step_idx, octave, vel, dyn, pressure):
        if active:
            has_analog_pressure = self.trig_mode in (TRIG_FSR, TRIG_MIC, TRIG_OPTICAL)
            add_7 = (dyn >= 320) or (has_analog_pressure and pressure >= 96)
            chord = diatonic_chord(
                self.scale_idx, step_idx, octave, ROOT_NOTE_OFFSET, add_seventh=add_7
            )
            cur = tuple(n for _, n in self.active_notes)
            if cur != chord:
                self.release_all_notes()
                self.play_notes(self.channel, chord, vel)
        else:
            self.release_all_notes()

    def _handle_arp_mode(self, now, active, step_idx, octave, vel, pitch_deg):
        # In ARP mode, either trigger active or tilt outside deadzone runs the arpeggiator
        running = active or (self.trig_mode == TRIG_AUTO)
        if not running:
            self.release_all_notes()
            self.arp_step = 0
            return

        # Pitch tilt gently adjusts arp rate (110ms..260ms per 16th/8th step)
        step_ms = clamp(int(185 - pitch_deg * 2), 95, 280)
        if now >= self.arp_next_at:
            self.arp_next_at = now + step_ms
            triad = diatonic_chord(self.scale_idx, step_idx, octave, ROOT_NOTE_OFFSET)
            pattern = (triad[0], triad[1], triad[2], clamp(triad[0] + 12, 0, 127), triad[2], triad[1])
            n = pattern[self.arp_step % len(pattern)]
            self.arp_step = (self.arp_step + 1) % len(pattern)
            self.release_all_notes()
            self.play_notes(self.channel, (n,), vel)

    def _handle_drum_mode(self, now, active, struck, pitch_deg, roll_deg, dyn, jerk, dx, dy):
        # Auto-release short drum gates after 90ms
        if self.active_notes and now >= self.nod_release_at:
            self.release_all_notes()

        # Direct switch/FSR strike fires Kick Drum
        if struck and self.trig_mode in (TRIG_SWITCH, TRIG_FSR):
            self.play_notes(DRUM_CHANNEL, (DRUM_KICK,), 118)
            self.nod_release_at = now + 90
            return

        # Directional inertial hits
        if (jerk >= NOD_JERK_THRESH or dyn >= NOD_DYN_THRESH) and (
            now - self.last_drum_at >= 125
        ):
            self.last_drum_at = now
            vel = clamp(55 + (dyn + jerk) // 16, 55, 127)
            if roll_deg <= -18:
                drum = DRUM_SNARE
            elif roll_deg >= 18:
                drum = DRUM_OPEN_HH if active else DRUM_CLOSED_HH
            elif pitch_deg >= 16:
                drum = DRUM_CRASH
            elif abs(dx) > abs(dy) * 2 and abs(dx) > 500:
                drum = DRUM_MID_TOM if dx > 0 else DRUM_LOW_TOM
            else:
                drum = DRUM_KICK
            self.play_notes(DRUM_CHANNEL, (drum,), vel)
            self.nod_release_at = now + 90

    def _handle_cc_mode(self, now, active, pitch_deg, roll_deg, dyn, pressure):
        if now - self.last_cc_at < CC_INTERVAL_MS:
            return
        self.last_cc_at = now
        # Roll -> Filter Cutoff (CC 74)
        cutoff = clamp(int(((roll_deg - ROLL_MIN_DEG) * 127) / (ROLL_MAX_DEG - ROLL_MIN_DEG)), 0, 127)
        # Pitch -> Mod Wheel (CC 1)
        mod = clamp(int(((pitch_deg - PITCH_MIN_DEG) * 127) / (PITCH_MAX_DEG - PITCH_MIN_DEG)), 0, 127)
        # Inertia or FSR pressure -> Expression (CC 11)
        expr = pressure if self.trig_mode in (TRIG_FSR, TRIG_MIC, TRIG_OPTICAL) else clamp(40 + dyn // 5, 0, 127)

        self.send_cc_filtered(self.channel, CC_FILTER_CUTOFF, cutoff)
        self.send_cc_filtered(self.channel, CC_MOD_WHEEL, mod)
        self.send_cc_filtered(self.channel, CC_EXPRESSION, expr)
        if self.trig_mode == TRIG_SWITCH:
            self.send_cc_filtered(self.channel, CC_SUSTAIN, 127 if active else 0)

    def _handle_drone_mode(self, struck, note, octave, vel, pitch_deg, roll_deg):
        """Organ pedal-point drone: trigger toggles sustained bass root; tilt plays melody."""
        if struck:
            if self.drone_latched:
                # Toggle drone off cleanly
                if self.drone_note >= 0:
                    self.send_midi(msg_note_off(self.channel, self.drone_note, 0), redundant=True)
                    if (self.channel, self.drone_note) in self.active_notes:
                        self.active_notes.remove((self.channel, self.drone_note))
                self.drone_latched = False
                self.drone_note = -1
            else:
                bass_oct = max(1, octave - 1)
                self.drone_note = scale_note(self.scale_idx, 0, bass_oct, ROOT_NOTE_OFFSET)
                self.drone_latched = True
                self.play_notes(self.channel, (self.drone_note,), clamp(vel - 18, 45, 110))

        outside = abs(roll_deg) >= DEADZONE_ROLL_DEG or abs(pitch_deg) >= DEADZONE_PITCH_DEG
        if outside and self.drone_latched:
            if note != self.drone_melody_note:
                old = self.drone_melody_note
                self.play_notes(self.channel, (note,), vel)
                if old >= 0 and old != self.drone_note:
                    self.send_midi(msg_note_off(self.channel, old, 0), redundant=True)
                    if (self.channel, old) in self.active_notes:
                        self.active_notes.remove((self.channel, old))
                self.drone_melody_note = note
        elif self.drone_melody_note >= 0:
            old = self.drone_melody_note
            if old != self.drone_note:
                self.send_midi(msg_note_off(self.channel, old, 0), redundant=True)
                if (self.channel, old) in self.active_notes:
                    self.active_notes.remove((self.channel, old))
            self.drone_melody_note = -1

    # --- 5x5 LED Matrix HUD ---

    def _update_neopixel(self, step_idx, oct_idx, playing):
        if self.np is None:
            return
        if self.muted or not playing:
            rgb = (4, 8, 16) if not self.muted else (0, 0, 0)
        else:
            # Map scale step & octave into low-power vibrant RGB (kept <60mA total)
            r = clamp(12 + oct_idx * 10, 0, 52)
            g = clamp(8 + (step_idx * 6) % 44, 0, 52)
            b = clamp(48 - oct_idx * 8, 8, 52)
            rgb = (r, g, b)
        for i in range(NEOPIXEL_COUNT):
            self.np[i] = rgb
        self.np.show()

    def render_hud(self, now, step_idx, oct_idx, playing):
        self._update_neopixel(step_idx, oct_idx, playing)
        if now < self._hud_until:
            return
        display.clear()
        if self.muted:
            display.set_pixel(2, 2, 3)
            return

        n_steps = max(1, len(SCALES[self.scale_idx][1]) - 1)
        n_octs = max(1, OCTAVE_MAX - OCTAVE_MIN)
        x = clamp((step_idx * 4) // n_steps, 0, 4)
        y = clamp(4 - ((oct_idx * 4) // n_octs), 0, 4)
        bright = 9 if playing else 4
        display.set_pixel(x, y, bright)
        if playing:
            # Subtle corner pulse indicator for active MIDI output
            display.set_pixel(0, 0, 3)

    # --- Main Step ---

    def step(self):
        now = running_time()
        self.poll_buttons(now)

        ax, ay, az = accelerometer.get_values()
        rx, ry, rz = orient_axes(ax, ay, az)

        # Unfiltered inertia metrics for snappy velocity/nod/drum triggers
        mag = int(math.sqrt(rx * rx + ry * ry + rz * rz))
        dyn = abs(mag - 1024)
        dx = rx - self.prev_ax
        dy = ry - self.prev_ay
        dz = rz - self.prev_az
        jerk = abs(dx) + abs(dy) + abs(dz)
        self.prev_ax, self.prev_ay, self.prev_az = rx, ry, rz

        # Filtered posture angles (EMA alpha=0.35) for rock-steady pitch/note aim
        raw_pitch, raw_roll = compute_pitch_roll(rx, ry, rz)
        rel_pitch = raw_pitch - self.zero_pitch
        rel_roll = raw_roll - self.zero_roll
        self.f_pitch = self.f_pitch * 0.65 + rel_pitch * 0.35
        self.f_roll = self.f_roll * 0.65 + rel_roll * 0.35

        oct_idx = self.oct_q.update(self.f_pitch)
        step_idx = self.note_q.update(self.f_roll)
        octave = OCTAVE_MIN + oct_idx
        note = scale_note(self.scale_idx, step_idx, octave, ROOT_NOTE_OFFSET)

        active, struck, vel, pressure = self.read_trigger(
            now, self.f_pitch, self.f_roll, dyn, jerk
        )

        if self.mode == MODE_GATE:
            self._handle_gate_mode(now, active, struck, note, vel, pressure, self.f_roll)
        elif self.mode == MODE_LEGATO:
            self._handle_legato_mode(now, active, note, vel, self.f_pitch, self.f_roll)
        elif self.mode == MODE_NOD:
            self._handle_nod_mode(now, active, note, dyn, jerk)
        elif self.mode == MODE_CHORD:
            self._handle_chord_mode(active, step_idx, octave, vel, dyn, pressure)
        elif self.mode == MODE_ARP:
            self._handle_arp_mode(now, active, step_idx, octave, vel, self.f_pitch)
        elif self.mode == MODE_DRUM:
            self._handle_drum_mode(
                now, active, struck, self.f_pitch, self.f_roll, dyn, jerk, dx, dy
            )
        elif self.mode == MODE_CC:
            self._handle_cc_mode(now, active, self.f_pitch, self.f_roll, dyn, pressure)
        elif self.mode == MODE_DRONE:
            self._handle_drone_mode(struck, note, octave, vel, self.f_pitch, self.f_roll)

        self.send_heartbeat(now)
        self.render_hud(now, step_idx, oct_idx, bool(self.active_notes) or (self.mode == MODE_CC and active))


def init_radio():
    radio.on()
    radio.config(
        length=RADIO_LENGTH,
        queue=RADIO_QUEUE,
        channel=RADIO_CHANNEL,
        power=RADIO_POWER,
        address=RADIO_ADDRESS,
        group=RADIO_GROUP,
        data_rate=radio.RATE_2MBIT,
    )


def main():
    init_radio()
    hat = HatInstrument()
    hat.configure_trigger_pin()
    display.show(Image.MUSIC_QUAVER)
    sleep(500)
    hat.calibrate(running_time())
    if 0 <= MIDI_PROGRAM <= 127:
        hat.send_midi(msg_program(hat.channel, MIDI_PROGRAM))

    while True:
        hat.step()
        sleep(LOOP_PERIOD_MS)


if __name__ == "__main__":
    main()
