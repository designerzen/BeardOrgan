#!/usr/bin/env python3
"""USB-Serial to Virtual MIDI Bridge for Beard Organ Receiver.

Use this when you don't have a hardware 5-pin DIN synth and want to play
software synths / DAWs (Ableton, GarageBand, Logic, FluidSynth, VCV Rack).

Setup:
  1. Set OUTPUT_MODE = "usb" in firmware/receiver/main.py (or dist/receiver_standalone.py)
     and flash it to the Receiver micro:bit.
  2. Install dependencies:
       pip install pyserial mido python-rtmidi
  3. Run:
       python tools/usb_midi_bridge.py --list
       python tools/usb_midi_bridge.py --serial COM5 --midi "Beard Organ"
     (On macOS/Linux, pass --virtual to create a virtual MIDI port automatically.
      On Windows, install loopMIDI and pass the name of your loopMIDI port.)
"""

import argparse
import sys

try:
    import serial
    from serial.tools import list_ports
except ImportError:
    serial = None
    list_ports = None

try:
    import mido
except ImportError:
    mido = None


def list_devices() -> None:
    print("Serial ports:")
    if list_ports is None:
        print("  (pyserial not installed: pip install pyserial)")
    else:
        for p in list_ports.comports():
            print(f"  {p.device:12s} - {p.description}")

    print("\nMIDI output ports:")
    if mido is None:
        print("  (mido not installed: pip install mido python-rtmidi)")
    else:
        for name in mido.get_output_names():
            print(f"  {name}")


def run_bridge(serial_port: str, midi_name: str, virtual: bool, verbose: bool) -> None:
    if serial is None or mido is None:
        print("Missing dependencies. Install with: pip install pyserial mido python-rtmidi", file=sys.stderr)
        sys.exit(1)

    midi_out = mido.open_output(midi_name, virtual=virtual)
    print(f"Opened MIDI output: {midi_out.name}")
    print(f"Listening on {serial_port} @ 115200 baud (Ctrl+C to stop)...")

    with serial.Serial(serial_port, 115200, timeout=0.1) as ser:
        try:
            while True:
                b = ser.read(1)
                if not b or b[0] != 0xAA:
                    continue
                len_b = ser.read(1)
                if not len_b:
                    continue
                mlen = len_b[0]
                if mlen not in (2, 3):
                    continue
                payload = ser.read(mlen)
                if len(payload) != mlen:
                    continue
                try:
                    msg = mido.Message.from_bytes(list(payload))
                except ValueError:
                    continue
                midi_out.send(msg)
                if verbose:
                    print(f"MIDI -> {msg}")
        except KeyboardInterrupt:
            print("\nStopping bridge...")
        finally:
            midi_out.close()


def main() -> None:
    ap = argparse.ArgumentParser(description="Beard Organ USB-Serial to MIDI bridge")
    ap.add_argument("--list", action="store_true", help="List available serial and MIDI ports")
    ap.add_argument("--serial", help="Serial port of Receiver micro:bit (e.g. COM5 or /dev/ttyACM0)")
    ap.add_argument("--midi", default="Beard Organ", help="Target MIDI output port name")
    ap.add_argument("--virtual", action="store_true", help="Create virtual MIDI port (macOS/Linux)")
    ap.add_argument("-v", "--verbose", action="store_true", help="Print forwarded MIDI messages")
    args = ap.parse_args()

    if args.list:
        list_devices()
        return
    if not args.serial:
        ap.error("--serial is required (or use --list to discover ports)")
    run_bridge(args.serial, args.midi, args.virtual, args.verbose)


if __name__ == "__main__":
    main()
