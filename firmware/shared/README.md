# Shared Protocol & MIDI Library (`firmware/shared/`)

Contains [`midi_proto.py`](midi_proto.py), shared by both Hat and Receiver firmwares and imported directly by the desktop test suite (`tests/`).

Includes:
- Binary radio packet framing (`pack_frame`, `unpack_frame`) with `0xB0` magic, `HAT_ID`, packet type, sequence number, and XOR checksum.
- Clamped MIDI 1.0 message builders (`msg_note_on`, `msg_note_off`, `msg_cc`, `msg_program`, `msg_chan_aftertouch`, `msg_pitch_bend`, `msg_all_notes_off`).
- 7 musical scales (`SCALES`), diatonic chord generator (`diatonic_chord`), General MIDI drum notes, and GM patch presets.
