#!/usr/bin/env python3
"""Automated End-of-Line (EoL) Factory QC Test Fixture for Beard Organ.

Verifies a Receiver + Hat UUT pair over USB serial (OUTPUT_MODE="usb" or "usb_raw"),
checks MIDI Note On / Note Off / Panic CC#123 / Test Chord reception, and records
a permanent CSV production QC log per serial number.

Usage:
  python manufacturing/qa/factory_test_fixture.py --serial COM5 --serial-number BO-2026-0001
  python manufacturing/qa/factory_test_fixture.py --self-test   # Dry-run without hardware
"""

from datetime import datetime, timezone
from pathlib import Path
import argparse
import csv
import sys
import time

try:
    import serial
except ImportError:
    serial = None


def parse_midi_stream(buf: bytearray) -> list[bytes]:
    """Extract complete 2- or 3-byte MIDI messages from either 0xAA-framed or raw bytes."""
    msgs = []
    while len(buf) > 0:
        if buf[0] == 0xAA:
            if len(buf) < 2:
                break
            mlen = buf[1]
            if mlen not in (2, 3):
                del buf[0]
                continue
            if len(buf) < 2 + mlen:
                break
            msgs.append(bytes(buf[2 : 2 + mlen]))
            del buf[: 2 + mlen]
        elif buf[0] & 0x80:
            hi = buf[0] & 0xF0
            mlen = 2 if hi in (0xC0, 0xD0) else (3 if hi in (0x80, 0x90, 0xA0, 0xB0, 0xE0) else 0)
            if mlen == 0:
                del buf[0]
                continue
            if len(buf) < mlen:
                break
            msgs.append(bytes(buf[:mlen]))
            del buf[:mlen]
        else:
            del buf[0]
    return msgs


def evaluate_qc_messages(msgs: list[bytes]) -> dict:
    note_ons = [m for m in msgs if (m[0] & 0xF0) == 0x90 and m[2] > 0]
    note_offs = [m for m in msgs if (m[0] & 0xF0) == 0x80 or ((m[0] & 0xF0) == 0x90 and m[2] == 0)]
    panics = [m for m in msgs if (m[0] & 0xF0) == 0xB0 and m[1] in (120, 123)]
    unique_notes = sorted({m[1] for m in note_ons})

    checks = {
        "has_note_on": len(note_ons) >= 3,
        "has_note_off": len(note_offs) >= 3,
        "has_pitch_variety": len(unique_notes) >= 2,
        "has_panic_or_watchdog": len(panics) >= 1,
    }
    return {
        "passed": all(checks.values()),
        "checks": checks,
        "note_on_count": len(note_ons),
        "note_off_count": len(note_offs),
        "unique_notes": unique_notes,
        "panic_count": len(panics),
    }


def append_qc_log(log_path: Path, serial_no: str, result: dict) -> None:
    new_file = not log_path.exists()
    with log_path.open("a", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        if new_file:
            wr.writerow(["timestamp_utc", "serial_number", "status", "note_ons", "note_offs", "unique_notes", "panics"])
        wr.writerow([
            datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            serial_no,
            "PASS" if result["passed"] else "FAIL",
            result["note_on_count"],
            result["note_off_count"],
            " ".join(map(str, result["unique_notes"])),
            result["panic_count"],
        ])


def run_self_test() -> int:
    # Simulate framed C-E-G test chord + Panic CC 123
    sample = bytearray()
    for n in (60, 64, 67):
        sample.extend([0xAA, 3, 0x90, n, 105, 0xAA, 3, 0x80, n, 0])
    sample.extend([0xAA, 3, 0xB0, 123, 0])
    msgs = parse_midi_stream(sample)
    res = evaluate_qc_messages(msgs)
    print("Self-test QC evaluation:", res)
    return 0 if res["passed"] else 1


def run_live_qc(port_name: str, serial_no: str, timeout_s: float, log_path: Path) -> int:
    if serial is None:
        print("ERROR: pyserial required (pip install pyserial)", file=sys.stderr)
        return 2

    print(f"=== Beard Organ Factory QC Fixture | UUT: {serial_no} ===")
    print("Operator Checklist (within timeout window):")
    print("  1. Press A+B on Receiver (C-E-G test chord)")
    print("  2. Trigger & tilt Hat unit across >=2 notes")
    print("  3. Press Receiver Panic button A (or Pin 2 footswitch)")
    print(f"Listening on {port_name} @ 115200 baud for up to {timeout_s:.0f}s...")

    buf = bytearray()
    captured = []
    deadline = time.monotonic() + timeout_s

    with serial.Serial(port_name, 115200, timeout=0.1) as ser:
        while time.monotonic() < deadline:
            chunk = ser.read(64)
            if chunk:
                buf.extend(chunk)
                for m in parse_midi_stream(buf):
                    captured.append(m)
                    print("  RX MIDI:", " ".join(f"{b:02X}" for b in m))
                if evaluate_qc_messages(captured)["passed"]:
                    break

    res = evaluate_qc_messages(captured)
    append_qc_log(log_path, serial_no, res)
    status = "PASS" if res["passed"] else "FAIL"
    print(f"\nQC RESULT [{serial_no}]: {status} -> {res}")
    print(f"Logged to {log_path}")
    return 0 if res["passed"] else 1


def main() -> None:
    ap = argparse.ArgumentParser(description="Beard Organ Factory EoL QC Test Fixture")
    ap.add_argument("--serial", help="Receiver USB serial port (e.g. COM5 / /dev/ttyACM0)")
    ap.add_argument("--serial-number", default="BO-DEV-0000", help="Unit serial number to log")
    ap.add_argument("--timeout", type=float, default=20.0, help="Test window in seconds")
    ap.add_argument("--log", default="qc_production_log.csv", help="Output CSV log path")
    ap.add_argument("--self-test", action="store_true", help="Run offline fixture verification")
    args = ap.parse_args()

    if args.self_test:
        sys.exit(run_self_test())
    if not args.serial:
        ap.error("--serial is required unless --self-test is specified")
    sys.exit(run_live_qc(args.serial, args.serial_number, args.timeout, Path(args.log)))


if __name__ == "__main__":
    main()
