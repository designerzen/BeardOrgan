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
