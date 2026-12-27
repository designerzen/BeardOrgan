# Radio & MIDI Protocol Specification — Beard Organ

This document specifies the wireless packet format and safety guarantees shared between `firmware/hat/main.py` and `firmware/receiver/main.py` via [`firmware/shared/midi_proto.py`](../firmware/shared/midi_proto.py).

---

## 1. Radio Link Parameters

Both micro:bits configure the Nordic nRF51/nRF52 2.4 GHz radio identically:

| Parameter | Default Value | Rationale |
|---|---|---|
| `channel` | `7` (`2407 MHz`) | Matches legacy Beard Organ sketches; configurable `0–83` to avoid busy Wi-Fi channels |
| `group` | `202` | Matches legacy Beard Organ sketches; isolates ensemble from nearby micro:bits |
| `address` | `0x75626974` | Hardware packet address filter (`"ubit"`) |
| `data_rate` | `radio.RATE_2MBIT` | Lowest airtime (`< 0.1 ms` per MIDI frame) and minimum collision probability |
| `power` | `6` (`0 dBm`) | Reliable 15–20 m stage range without excessive AAA battery drain |
| `length` | `16` bytes | Fits all framed MIDI, heartbeat, and sync packets with minimal RAM overhead |
| `queue` | `16` packets | Buffers rapid 4-note chords and expression bursts without drops |

---

## 2. Binary Frame Format

Every packet transmitted via `radio.send_bytes()` uses a compact 5-byte envelope around a 0–11 byte payload:

```text
Byte:   [ 0 ]     [ 1 ]            [ 2 ]   [ 3 ]   [ 4 .. 4+LEN-1 ]   [ 4+LEN ]
Field:  MAGIC     HAT_ID | TYPE    SEQ     LEN     PAYLOAD            XOR_CHK
Value:  0xB0      (id<<4) | type   0..255  0..11   raw bytes          XOR(0..3+LEN)
```

### Field Definitions
- **`MAGIC` (`0xB0`)**: Frame sync marker rejecting unrelated packets on the same channel.
- **`HAT_ID` (bits 7–4)**: Transmitter identity (`0–15`), enabling up to **16 hats** to stream concurrently to one Receiver.
- **`TYPE` (bits 3–0)**:
  - `0x01` (`PKT_MIDI`) — Payload is a complete 2-byte or 3-byte MIDI 1.0 channel voice message.
  - `0x02` (`PKT_HEARTBEAT`) — 4-byte keepalive `[mode, scale_idx, channel, flags]` sent every `600 ms`.
  - `0x03` (`PKT_PANIC`) — Immediate All-Notes-Off request. Payload `[chan]` clears this hat; `[0xFF]` triggers global panic across all 16 MIDI channels.
  - `0x04` (`PKT_SYNC`) — Reserved for future bidirectional configuration/preset sync.
- **`SEQ` (`0–255`)**: Per-hat rolling sequence counter. The Receiver tracks `last_seq[hat_id]` and drops exact duplicate sequence numbers.
- **`LEN` (`0–11`)**: Exact payload length in bytes. Receiver verifies `len(frame) == 5 + LEN`.
- **`XOR_CHK`**: Bitwise XOR of all preceding bytes (`frame[0] ^ frame[1] ^ ... ^ frame[3+LEN]`). Any bit flip drops the packet before it can reach the MIDI UART.

### Example: Note On Middle C (`C4`, Velocity `110`, Channel 1, Hat 0, Seq 42)
```text
B0  01  2A  03  90  3C  6E  5A
│   │   │   │   └── MIDI: 0x90 (Note On Ch1), 0x3C (60=C4), 0x6E (110)
│   │   │   └────── Payload Length = 3
│   │   └────────── Seq = 42 (0x2A)
│   └────────────── Hat 0 (0x0) | PKT_MIDI (0x1)
└────────────────── MAGIC = 0xB0
                                └── XOR Checksum = 0x5A
```

---

## 3. Reliability & Stuck-Note Protection

Wireless instruments on stage face two classic hazards: dropped **Note Off** packets and sudden transmitter dropout (dead battery / walking out of range). Beard Organ mitigates both:

1. **Redundant Note Off & Panic**:
   - Every `Note Off` and `Panic` packet is transmitted **twice** (2 ms apart) with the **same `SEQ` number**.
   - If both packets arrive, the Receiver silently drops the duplicate (`seq == last_seq[hat_id]`).
   - If RF interference destroys packet #1, packet #2 delivers the Note Off cleanly with only 2 ms delay.
2. **Per-Hat Active Note Tracker + Watchdog Failsafe**:
   - The Receiver maintains `active_notes[hat_id]` (a set of all currently held `(channel, note)` pairs) and `last_seen[hat_id]`.
   - The Hat transmits `PKT_HEARTBEAT` every **600 ms** even while holding a sustained note silently.
   - If the Receiver sees no packet from `hat_id` for **`WATCHDOG_TIMEOUT_MS` (2,500 ms)** while `active_notes[hat_id]` is non-empty, it automatically emits explicit **`Note Off`** for every held note plus **`CC#123` (All Notes Off)**!

---

## 4. USB-Serial Bridge Framing (`OUTPUT_MODE = "usb"`)

When the Receiver runs in USB mode (`115,200 baud 8-N-1`), each validated MIDI message is wrapped in a 2-byte sync prefix for [`tools/usb_midi_bridge.py`](../tools/usb_midi_bridge.py):

```text
[ 0xAA ]  [ MIDI_LEN (2 or 3) ]  [ MIDI_BYTE_0 .. MIDI_BYTE_(LEN-1) ]
```

Using `0xAA` as a frame marker lets the desktop bridge resynchronize cleanly even if plugged in mid-stream.
